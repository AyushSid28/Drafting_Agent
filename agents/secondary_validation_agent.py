#!/usr/bin/env python3
"""
Secondary Validation Agent for Legal Document Processing
Extracts and validates data from uploaded documents for missing field completion
"""

import asyncio
import json
import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from pydantic import BaseModel, Field

from base_agent import BaseAgent
from agents.validation_agent import ValidationAgent, ValidationState, ValidationResult, FieldStatus, DocumentStructure
from agents.user_interaction_agent import UserInteractionState, UploadedDocument
from services.llm_service import LLMService
from config import config


class SecondaryValidationState(BaseModel):
    """State for secondary validation process"""
    original_validation_state: ValidationState
    user_interaction_state: UserInteractionState
    uploaded_document: Optional[UploadedDocument]  # Make this optional
    target_missing_fields: List[str]
    secondary_extracted_metadata: Dict[str, Any]
    secondary_validation_state: ValidationState
    secondary_timestamp: str
    qa_patterns_detected: bool = False
    qa_mappings: Dict[str, str] = {}


class SecondaryValidationAgent(BaseAgent):
    """
    Secondary Validation Agent for Legal Document Processing
    
    Responsibilities:
    1. Extract metadata from uploaded document using same extraction logic
    2. Detect question-answer patterns in documents
    3. Map extracted data to missing fields using semantic reasoning
    4. Validate field completeness and quality
    5. Provide reasoning for all decisions
    6. Prepare data for consolidation
    """
    
    def __init__(self):
        super().__init__("secondary_validation_agent")
        self.llm_service = LLMService()
        self.logger = logging.getLogger(f"{__name__}.SecondaryValidationAgent")
        
        # Reuse validation agent for consistency
        self.validation_agent = ValidationAgent()

    async def validate_uploaded_document(self, user_interaction_state: UserInteractionState, 
                                       original_validation_state: ValidationState) -> SecondaryValidationState:
        """
        Validate uploaded document and extract missing field data
        
        Args:
            user_interaction_state: State from user interaction agent
            original_validation_state: Original validation state with found/missing fields
            
        Returns:
            SecondaryValidationState with extracted and validated data
        """
        self.logger.info("Starting secondary validation of uploaded document")
        
        # Handle case where no document was uploaded
        if not user_interaction_state.uploaded_document:
            self.logger.warning("No uploaded document available for secondary validation")
            
            # Return a state indicating no document was processed
            return SecondaryValidationState(
                original_validation_state=original_validation_state,
                user_interaction_state=user_interaction_state,
                uploaded_document=None,  # Now allowed since we made it optional
                target_missing_fields=[],
                secondary_extracted_metadata={},
                secondary_validation_state=ValidationState(
                    document_id=f"{original_validation_state.document_id}_secondary",
                    extracted_metadata={},
                    expected_fields=[],
                    found_fields=[],
                    missing_fields=[],
                    document_structure=DocumentStructure(),
                    validation_timestamp=datetime.now().isoformat()
                ),
                secondary_timestamp=datetime.now().isoformat(),
                qa_patterns_detected=False,
                qa_mappings={}
            )
        
        uploaded_doc = user_interaction_state.uploaded_document
        
        # Get target missing fields (only the ones we're looking for)
        from agents.user_interaction_agent import UserInteractionAgent
        user_interaction_agent = UserInteractionAgent()
        target_missing_fields = user_interaction_agent.get_missing_fields_for_secondary_validation(user_interaction_state)
        
        # Initialize secondary validation state
        state = SecondaryValidationState(
            original_validation_state=original_validation_state,
            user_interaction_state=user_interaction_state,
            uploaded_document=uploaded_doc,
            target_missing_fields=target_missing_fields,
            secondary_extracted_metadata={},
            secondary_validation_state=ValidationState(
                document_id=f"{original_validation_state.document_id}_secondary",
                extracted_metadata={},
                expected_fields=target_missing_fields,  # Only validate missing fields
                found_fields=[],
                missing_fields=[],
                document_structure=DocumentStructure(),
                validation_timestamp=datetime.now().isoformat()
            ),
            secondary_timestamp=datetime.now().isoformat(),
            qa_patterns_detected=False,
            qa_mappings={}
        )
        
        try:
            # Step 1: Extract metadata from uploaded document
            state.secondary_extracted_metadata = await self._extract_metadata_from_uploaded_document(uploaded_doc)
            
            # Step 2: Detect Q&A patterns in the document
            qa_detection_result = await self._detect_qa_patterns(uploaded_doc.extracted_text)
            state.qa_patterns_detected = qa_detection_result['detected']
            state.qa_mappings = qa_detection_result['mappings']
            
            # Step 3: Initialize found and missing fields lists
            found_fields = []
            missing_fields = []
            
            # Step 4: Process Q&A mappings first (highest priority)
            if state.qa_patterns_detected and state.qa_mappings:
                self.logger.info(f"Processing {len(state.qa_mappings)} Q&A mappings")
                for field_name, value in state.qa_mappings.items():
                    # Create ValidationResult for Q&A mapping regardless of target fields
                    qa_result = ValidationResult(
                        field_name=field_name,
                        expected_value=field_name,
                        extracted_value=str(value),
                        confidence=0.95,  # High confidence for direct Q&A mapping
                        status=FieldStatus.FOUND,
                        reasoning=f"Directly mapped from Q&A pattern: '{field_name}' found in uploaded document",
                        source_section=None
                    )
                    found_fields.append(qa_result)
                    self.logger.info(f"Added Q&A mapping to found fields: {field_name} = {value}")
                    self.logger.info(f"Created ValidationResult: {qa_result.field_name} = {qa_result.extracted_value} (status: {qa_result.status})")
            
            # Step 5: Process remaining target fields using semantic mapping
            # Get target fields that weren't found via Q&A
            found_field_names = {field.field_name for field in found_fields}
            remaining_target_fields = [field for field in target_missing_fields if field not in found_field_names]
            
            if remaining_target_fields:
                mapped_fields = await self._map_entities_to_missing_fields(
                    state.secondary_extracted_metadata, 
                    remaining_target_fields,
                    qa_mappings={},  # No Q&A mappings for remaining fields
                    qa_detected=False
                )
                
                # Validate mapped fields
                semantic_found_fields, semantic_missing_fields = await self._validate_mapped_fields(mapped_fields, remaining_target_fields)
                found_fields.extend(semantic_found_fields)
                missing_fields.extend(semantic_missing_fields)
            
            # Step 6: Add missing fields for any target fields not found
            found_field_names = {field.field_name for field in found_fields}
            for field_name in target_missing_fields:
                if field_name not in found_field_names:
                    missing_result = ValidationResult(
                        field_name=field_name,
                        expected_value=field_name,
                        status=FieldStatus.MISSING,
                        reasoning="No matching data found in uploaded document"
                    )
                    missing_fields.append(missing_result)
            
            # Step 7: Update secondary validation state
            state.secondary_validation_state.found_fields = found_fields
            state.secondary_validation_state.missing_fields = missing_fields
            state.secondary_validation_state.extracted_metadata = state.secondary_extracted_metadata
            
            self.logger.info(f"Secondary validation completed: {len(found_fields)} found, {len(missing_fields)} still missing")
            self.logger.info(f"Q&A patterns detected: {state.qa_patterns_detected}")
            self.logger.info(f"Q&A mappings processed: {len(state.qa_mappings)}")
            
            # Debug: Log the found fields
            for field in found_fields:
                self.logger.info(f"Found field: {field.field_name} = {field.extracted_value} (confidence: {field.confidence})")
            
            return state
            
        except Exception as e:
            self.logger.error(f"Secondary validation failed: {str(e)}")
            raise

    async def _detect_qa_patterns(self, text: str) -> Dict[str, Any]:
        """
        Detect question-answer patterns in the document text
        
        Args:
            text: The document text to analyze
            
        Returns:
            Dict with 'detected' boolean and 'mappings' dict
        """
        self.logger.info("Detecting Q&A patterns in uploaded document")
        
        # Common Q&A patterns
        qa_patterns = [
            r'([^:]+):\s*\n\s*([^\n]+)',  # "Question:\nAnswer"
            r'([^?]+\?)\s*\n\s*([^\n]+)',  # "Question?\nAnswer"
            r'([^:]+):\s*([^\n]+)',        # "Question: Answer"
            r'([^?]+\?)\s*([^\n]+)',       # "Question? Answer"
        ]
        
        mappings = {}
        detected = False
        
        # Try to extract Q&A pairs using regex patterns
        for pattern in qa_patterns:
            matches = re.findall(pattern, text, re.MULTILINE | re.IGNORECASE)
            if matches:
                detected = True
                for question, answer in matches:
                    # Clean up the question and answer
                    clean_question = question.strip()
                    clean_answer = answer.strip()
                    
                    # Map to our target fields
                    mapped_field = self._map_question_to_field(clean_question)
                    if mapped_field:
                        mappings[mapped_field] = clean_answer
                        self.logger.info(f"Q&A Mapping: '{clean_question}' -> '{mapped_field}' = '{clean_answer}'")
        
        # If regex didn't work well, try LLM-based Q&A detection
        if not detected or len(mappings) < 3:  # If we didn't find enough mappings
            llm_qa_result = await self._detect_qa_with_llm(text)
            if llm_qa_result['detected']:
                detected = True
                mappings.update(llm_qa_result['mappings'])
        
        return {
            'detected': detected,
            'mappings': mappings
        }

    def _map_question_to_field(self, question: str) -> Optional[str]:
        """
        Map a question to our target field names using semantic matching
        
        Args:
            question: The question text
            
        Returns:
            Target field name or None if no match
        """
        question_lower = question.lower()
        
        # Direct mappings
        field_mappings = {
            "seller's guarantor": "Seller's Guarantor",
            "seller guarantor": "Seller's Guarantor",
            "buyer's guarantor": "Buyer's Guarantor", 
            "buyer guarantor": "Buyer's Guarantor",
            "target company": "Target Company",
            "target": "Target Company",
            "cash at closing": "Cash at Closing / Deferred",
            "cash at closing / deferred": "Cash at Closing / Deferred",
            "deferred": "Cash at Closing / Deferred",
            "purchase price adjustments": "Purchase Price Adjustments",
            "price adjustments": "Purchase Price Adjustments",
            "material contracts": "Material Contracts",
            "contracts": "Material Contracts",
            "indemnified party": "Indemnified Party / Claim",
            "indemnified party / claim": "Indemnified Party / Claim",
            "regulatory approvals": "Regulatory Approvals",
            "approvals": "Regulatory Approvals"
        }
        
        # Check for exact matches first
        for key, field in field_mappings.items():
            if key in question_lower:
                return field
        
        # Check for partial matches
        for key, field in field_mappings.items():
            if any(word in question_lower for word in key.split()):
                return field
        
        return None

    async def _detect_qa_with_llm(self, text: str) -> Dict[str, Any]:
        """
        Use LLM to detect Q&A patterns in the document
        
        Args:
            text: Document text
            
        Returns:
            Dict with 'detected' boolean and 'mappings' dict
        """
        prompt = f"""
        You are an expert legal document analyst. Analyze this document and extract any question-answer pairs.

        TARGET FIELDS (only map to these specific field names):
        - Seller's Guarantor
        - Buyer's Guarantor  
        - Target Company
        - Cash at Closing / Deferred
        - Purchase Price Adjustments
        - Material Contracts
        - Indemnified Party / Claim
        - Regulatory Approvals

        DOCUMENT TEXT:
        {text}

        INSTRUCTIONS:
        1. Look for any question-answer patterns in the document
        2. Map questions to the target field names above
        3. Extract the corresponding answers
        4. Return ONLY a JSON object with target field names as keys and answers as values

        EXAMPLE OUTPUT:
        {{
            "Seller's Guarantor": "Ron Wesley",
            "Buyer's Guarantor": "Hermione Granger Inc.",
            "Target Company": "Hogsmeade Ventures Ltd.",
            "Cash at Closing / Deferred": "$8M at closing, $2M deferred",
            "Purchase Price Adjustments": "Net debt adjustment, working capital true-up",
            "Material Contracts": "Customer contracts, supplier agreements",
            "Indemnified Party / Claim": "Buyer indemnified for pre-closing tax claims",
            "Regulatory Approvals": "Competition authority, sector regulator"
        }}

        If no Q&A patterns are found, return an empty object {{}}.
        """
        
        try:
            response = await self.llm_service.analyze_document(
                document_text=text,
                analysis_type="qa_detection",
                custom_prompt=prompt
            )
            
            # Parse the response
            if isinstance(response, dict):
                if 'analysis' in response:
                    analysis = response['analysis']
                    if isinstance(analysis, str):
                        try:
                            mappings = json.loads(analysis)
                        except json.JSONDecodeError:
                            mappings = {}
                    else:
                        mappings = analysis
                else:
                    mappings = response
            elif isinstance(response, str):
                try:
                    mappings = json.loads(response)
                except json.JSONDecodeError:
                    mappings = {}
            else:
                mappings = {}
            
            # Validate that mappings contain only target fields
            valid_mappings = {}
            target_fields = [
                "Seller's Guarantor", "Buyer's Guarantor", "Target Company",
                "Cash at Closing / Deferred", "Purchase Price Adjustments",
                "Material Contracts", "Indemnified Party / Claim", "Regulatory Approvals"
            ]
            
            for field, value in mappings.items():
                if field in target_fields and value and value != 'None':
                    valid_mappings[field] = str(value)
            
            return {
                'detected': len(valid_mappings) > 0,
                'mappings': valid_mappings
            }
            
        except Exception as e:
            self.logger.error(f"Error in LLM Q&A detection: {str(e)}")
            return {
                'detected': False,
                'mappings': {}
            }

    async def _extract_metadata_from_uploaded_document(self, uploaded_doc: UploadedDocument) -> Dict[str, Any]:
        """Extract metadata from uploaded document using same extraction logic as original"""
        
        self.logger.info(f"Extracting metadata from uploaded document: {uploaded_doc.filename}")
        
        # Use the same extraction logic as the original extraction agent
        # This ensures consistency in how we extract data
        
        extracted_text = uploaded_doc.extracted_text
        if not extracted_text:
            raise ValueError("No extracted text available from uploaded document")
        
        # Create metadata structure similar to original extraction
        metadata = {
            "text": extracted_text,
            "filename": uploaded_doc.filename,
            "file_path": uploaded_doc.file_path,
            "file_size": uploaded_doc.file_size,
            "upload_timestamp": uploaded_doc.upload_timestamp,
            "structured_fields": {},
            "legal_entities": {},
            "document_type": {}
        }
        
        # Extract legal entities using LLM (same as original validation agent)
        legal_entities = await self._extract_legal_entities(extracted_text)
        metadata["legal_entities"] = legal_entities
        
        # Extract document structure
        document_structure = await self._analyze_document_structure(metadata)
        metadata["document_structure"] = document_structure
        
        # Extract structured fields using semantic mapping
        structured_fields = await self._extract_structured_fields(extracted_text)
        metadata["structured_fields"] = structured_fields
        
        self.logger.info(f"Extracted metadata with {len(structured_fields)} structured fields")
        self.logger.info(f"Structured fields type: {type(structured_fields)}")
        self.logger.info(f"Structured fields: {structured_fields}")
        return metadata

    async def _extract_legal_entities(self, text: str) -> Dict[str, Any]:
        """Extract legal entities using LLM (same as original validation agent)"""
        
        prompt = f"""
        You are a senior M&A paralegal and contract data analyst. Extract structured metadata from this legal document.
        
        Extract the following entities and return as JSON:
        
        1. LEGAL_ENTITIES:
        - Buyer, Buyer Address, Seller, Seller Address
        - Target Company, Target Address
        - Professional Advisers (law firms, accountants, etc.)
        
        2. FINANCIAL_TERMS:
        - Price, Deferred Consideration, Earn-out amounts
        - Indemnity Caps, Escrow amounts
        - Payment terms, currency
        
        3. TEMPORAL_ENTITIES:
        - Closing Date, Target Closing
        - Exclusivity Period, Due Diligence Period
        - Key milestone dates
        
        4. LEGAL_REFERENCES:
        - Defined terms (quoted or capitalized)
        - Cross-references to other documents
        - Governing Law, Dispute Forum
        
        5. COMPLIANCE_ENTITIES:
        - Regulatory Approvals required
        - Tax Audit provisions
        - Disclosure requirements
        
        6. RISK_ENTITIES:
        - Warranties scope and duration
        - Indemnity provisions
        - Material Adverse Effect definitions
        
        7. DOCUMENT_STRUCTURE:
        - Major sections/clauses with numbers
        - Section headings and purposes
        - Document hierarchy
        
        For each entity found, provide:
        - entity_name: The type of entity
        - value: The actual text/value as it appears
        - section: Where it's mentioned (e.g., "2.1 (Purchase Price)")
        - confidence: Your confidence (0.0-1.0)
        - reasoning: Brief explanation of why you identified this
        
        If an entity is not found, mark as "[Not specified]".
        
        Document text:
        {text}
        """
        
        try:
            response = await self.llm_service.analyze_document(
                document_text=text,
                analysis_type="legal_entity_extraction",
                custom_prompt=prompt
            )
            
            return response.get('analysis', {})
            
        except Exception as e:
            self.logger.error(f"Error extracting legal entities: {str(e)}")
            return {}

    async def _analyze_document_structure(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze document structure (same as original validation agent)"""
        
        prompt = """
        You are a senior legal document analyst. Analyze the provided document structure and identify:
        
        1. All main headings/sections present in the document
        2. The document type (LOI, SPA, etc.)
        3. Any structural patterns or organization
        
        Expected headings for LOI documents:
        - Definitions & Interpretation
        - Sale and Transfer  
        - Consideration & Adjustment
        - Conditions Precedent (CPs)
        - Closing
        - Seller Warranties
        - Buyer Warranties
        - Covenants
        - Indemnities & Limitations
        - Employees & Benefits
        - Data, IP, Privacy, Data Room
        - Miscellaneous
        - Governing Law & Disputes
        - Schedules & Annexes
        
        Document metadata: {{ metadata }}
        
        Provide your analysis in JSON format:
        {
            "document_type": "LOI",
            "headings_found": ["heading1", "heading2"],
            "missing_headings": ["missing1", "missing2"],
            "structure_analysis": "reasoning about document structure"
        }
        """
        
        try:
            analysis_result = await self.llm_service.analyze_document(
                document_text=str(metadata.get('text', '')),
                analysis_type="structure_analysis",
                custom_prompt=prompt
            )
            
            return analysis_result.get('analysis', {})
            
        except Exception as e:
            self.logger.error(f"Error analyzing document structure: {str(e)}")
            return {}

    async def _extract_structured_fields(self, text: str) -> Dict[str, Any]:
        """Extract structured fields using semantic mapping"""
        
        prompt = f"""
        You are an expert legal data extraction AI. Extract structured field data from this document.
        
        Focus on extracting the following field types:
        - Organizations (companies, entities)
        - Financial amounts and currencies
        - Dates and time periods
        - Legal jurisdictions and governing law
        - Transaction types and structures
        - Addresses and locations
        
        For each field found, provide:
        - value: The actual value as it appears
        - confidence: Your confidence (0.0-1.0)
        - reasoning: Brief explanation of extraction
        
        Document text:
        {text}
        
        Return as JSON with field names as keys.
        """
        
        try:
            response = await self.llm_service.analyze_document(
                document_text=text,
                analysis_type="structured_field_extraction",
                custom_prompt=prompt
            )
            
            return response.get('analysis', {})
            
        except Exception as e:
            self.logger.error(f"Error extracting structured fields: {str(e)}")
            return {}

    async def _map_entities_to_missing_fields(self, metadata: Dict[str, Any], 
                                            target_fields: List[str],
                                            qa_mappings: Dict[str, str] = None,
                                            qa_detected: bool = False) -> Dict[str, Any]:
        """Map extracted entities to missing fields using semantic reasoning and Q&A detection"""
        
        # If Q&A patterns were detected, use those mappings first
        if qa_detected and qa_mappings:
            self.logger.info(f"Using Q&A mappings: {qa_mappings}")
            mapping = {}
            
            for field_name in target_fields:
                if field_name in qa_mappings:
                    # Field found through Q&A detection
                    value = qa_mappings[field_name]
                    mapping[field_name] = {
                        "extracted_value": value,
                        "confidence": 0.95,  # High confidence for direct Q&A mapping
                        "reasoning": f"Directly mapped from Q&A pattern: '{field_name}' found in uploaded document",
                        "source_section": None,
                        "status": "found"
                    }
                else:
                    # Field not found in Q&A patterns
                    mapping[field_name] = {
                        "extracted_value": None,
                        "confidence": 0.0,
                        "reasoning": f"No Q&A pattern found for '{field_name}' in uploaded document",
                        "source_section": None,
                        "status": "missing"
                    }
            
            return mapping
        
        # Get structured fields from extraction
        structured_fields = metadata.get('structured_fields', {})
        
        # Convert structured fields to a format for LLM analysis
        extracted_data = {}
        
        # Handle different types of structured_fields
        if isinstance(structured_fields, dict):
            for field_name, field_data in structured_fields.items():
                if isinstance(field_data, dict) and 'value' in field_data:
                    extracted_data[field_name] = field_data['value']
                else:
                    extracted_data[field_name] = field_data
        elif isinstance(structured_fields, str):
            # If it's a string, try to parse it as JSON
            try:
                parsed_fields = json.loads(structured_fields)
                if isinstance(parsed_fields, dict):
                    for field_name, field_data in parsed_fields.items():
                        if isinstance(field_data, dict) and 'value' in field_data:
                            extracted_data[field_name] = field_data['value']
                        else:
                            extracted_data[field_name] = field_data
            except (json.JSONDecodeError, TypeError):
                extracted_data = {"raw_text": structured_fields}
        else:
            # Fallback to empty dict
            extracted_data = {}
        
        # Advanced semantic reasoning for missing fields only
        prompt = f"""
        You are an expert legal data mapping AI with deep understanding of M&A transactions and semantic relationships.

        TASK: Map extracted entities to specific missing fields using advanced semantic reasoning.

        TARGET MISSING FIELDS (only map to these):
        {json.dumps(target_fields, indent=2)}

        EXTRACTED DATA:
        {json.dumps(extracted_data, indent=2)}

        SEMANTIC MAPPING STRATEGY:
        1. **Entity Recognition**: Identify all entities (organizations, persons, locations, dates, amounts)
        2. **Contextual Understanding**: Understand the role of each entity in the transaction
        3. **Semantic Matching**: Map based on meaning, not just string similarity
        4. **Relationship Analysis**: Understand how entities relate to each other

        MAPPING LOGIC:
        - **Organizations**: Map to Seller, Buyer, Target Company based on context and roles
        - **Locations**: Map to addresses, jurisdictions, governing law
        - **Amounts**: Map to Enterprise Value, Purchase Price, etc.
        - **Dates**: Map to Closing Date, Longstop Date
        - **Transaction Details**: Map to Transaction Type, Structure

        SEMANTIC REASONING EXAMPLES:
        - **Entity Role Analysis**: If you find organization names, analyze their roles:
          * Who is selling? Who is buying? What is the target?
        - **Financial Value Recognition**: If you find monetary amounts or currency codes:
          * "EUR 52,000,000" or "EUR" → Enterprise Value / Price
          * Any currency code (EUR, USD, GBP, etc.) → Enterprise Value / Price
        - **Date Pattern Recognition**: If you find date patterns:
          * "31 July 2025", "December 15, 2024" → Closing Date / Longstop
        - **Jurisdiction Recognition**: If you find location/jurisdiction references:
          * "Sweden", "England and Wales", "New York" → Governing Law / Dispute Forum

        OUTPUT FORMAT:
        Return ONLY a JSON object with exact target field names as keys. For each field, provide:
        {{
            "Seller": {{
                "value": "entity_value_or_null",
                "reasoning": "Semantic reasoning for why this entity maps to Seller"
            }},
            "Buyer": {{
                "value": "entity_value_or_null", 
                "reasoning": "Semantic reasoning for why this entity maps to Buyer"
            }},
            ... (only the target missing fields)
        }}

        CRITICAL: 
        - Only map to the target missing fields provided
        - Use semantic understanding, not string matching
        - Provide detailed reasoning for each mapping decision
        - If an entity's role is unclear, set value to null but still provide reasoning
        """
        
        # Use LLM for semantic mapping
        mapping_result = await self.llm_service.analyze_document(
            document_text=str(metadata.get('text', '')),
            analysis_type="entity_mapping",
            custom_prompt=prompt
        )
        
        # Parse the mapping from LLM response
        mapping = None
        try:
            self.logger.info(f"LLM mapping_result type: {type(mapping_result)}")
            self.logger.info(f"LLM mapping_result: {mapping_result}")
            
            if isinstance(mapping_result, dict):
                if 'mapping' in mapping_result:
                    mapping = mapping_result['mapping']
                elif 'analysis' in mapping_result:
                    analysis = mapping_result['analysis']
                    if isinstance(analysis, str):
                        try:
                            mapping = json.loads(analysis)
                        except json.JSONDecodeError:
                            mapping = analysis
                    else:
                        mapping = analysis
                else:
                    mapping = mapping_result
            elif isinstance(mapping_result, str):
                try:
                    mapping = json.loads(mapping_result)
                except json.JSONDecodeError:
                    mapping = None
            
            # Convert mapping to expected format
            if isinstance(mapping, dict):
                flat_mapping = {}
                for field_name, value in mapping.items():
                    if field_name in target_fields:  # Only include target fields
                        if isinstance(value, dict) and 'value' in value and 'reasoning' in value:
                            val = value.get('value')
                            reasoning = value.get('reasoning', f"LLM semantically mapped '{field_name}' from uploaded document")
                            flat_mapping[field_name] = {
                                "extracted_value": str(val) if val and val != 'None' else None,
                                "confidence": 1.0,
                                "reasoning": reasoning,
                                "source_section": None,
                                "status": "found" if val and val != 'None' else "missing"
                            }
                        elif isinstance(value, dict):
                            if 'extracted_value' in value:
                                flat_mapping[field_name] = value
                            else:
                                val = str(value)
                                flat_mapping[field_name] = {
                                    "extracted_value": val if val != 'None' else None,
                                    "confidence": 1.0,
                                    "reasoning": f"LLM mapped '{field_name}' from uploaded document with semantic understanding.",
                                    "source_section": None,
                                    "status": "found" if val and val != 'None' else "missing"
                                }
                        elif isinstance(value, list):
                            val = ', '.join(str(i) for i in value)
                            flat_mapping[field_name] = {
                                "extracted_value": val if val else None,
                                "confidence": 1.0,
                                "reasoning": f"LLM semantically mapped '{field_name}' from uploaded document (list).",
                                "source_section": None,
                                "status": "found" if val else "missing"
                            }
                        else:
                            val = str(value) if value is not None else None
                            flat_mapping[field_name] = {
                                "extracted_value": val if val != 'None' else None,
                                "confidence": 1.0,
                                "reasoning": f"LLM semantically mapped '{field_name}' from uploaded document using semantic understanding.",
                                "source_section": None,
                                "status": "found" if val and val != 'None' else "missing"
                            }
                mapping = flat_mapping
            else:
                mapping = None
                
        except Exception as e:
            self.logger.error(f"Failed to parse LLM mapping: {e}")
            mapping = None
        
        # Fallback: Use basic field mapping for missing fields
        if not mapping:
            mapping = {}
            for field in target_fields:
                mapping[field] = {
                    "extracted_value": None,
                    "confidence": 0.0,
                    "reasoning": f"No value found for '{field}' in uploaded document",
                    "source_section": None,
                    "status": "missing"
                }
        
        return mapping

    async def _validate_mapped_fields(self, mapped_fields: Dict[str, Any], 
                                    target_fields: List[str]) -> Tuple[List[ValidationResult], List[ValidationResult]]:
        """Validate mapped fields and categorize as found/missing"""
        
        found_fields = []
        missing_fields = []
        
        for field_name in target_fields:
            field_data = mapped_fields.get(field_name, {})
            
            if field_data.get('status') == 'found' and field_data.get('extracted_value'):
                # Field found with data
                result = ValidationResult(
                    field_name=field_name,
                    expected_value=field_name,
                    extracted_value=field_data.get('extracted_value'),
                    confidence=field_data.get('confidence', 0.0),
                    status=FieldStatus.FOUND,
                    reasoning=field_data.get('reasoning', 'Field successfully extracted from uploaded document'),
                    source_section=field_data.get('source_section')
                )
                found_fields.append(result)
                
            elif field_data.get('status') == 'partial':
                # Field partially found
                result = ValidationResult(
                    field_name=field_name,
                    expected_value=field_name,
                    extracted_value=field_data.get('extracted_value'),
                    confidence=field_data.get('confidence', 0.0),
                    status=FieldStatus.PARTIAL,
                    reasoning=field_data.get('reasoning', 'Partial data found in uploaded document'),
                    source_section=field_data.get('source_section')
                )
                found_fields.append(result)
                
            else:
                # Field still missing
                result = ValidationResult(
                    field_name=field_name,
                    expected_value=field_name,
                    status=FieldStatus.MISSING,
                    reasoning="No matching data found in uploaded document"
                )
                missing_fields.append(result)
        
        return found_fields, missing_fields

    def get_secondary_validation_summary(self, state: SecondaryValidationState) -> Dict[str, Any]:
        """Get summary of secondary validation results"""
        
        total_target_fields = len(state.target_missing_fields)
        found_fields = len(state.secondary_validation_state.found_fields)
        still_missing = len(state.secondary_validation_state.missing_fields)
        
        return {
            "document_id": state.original_validation_state.document_id,
            "uploaded_filename": state.uploaded_document.filename if state.uploaded_document else "No document uploaded",
            "target_missing_fields": state.target_missing_fields,
            "total_target_fields": total_target_fields,
            "found_fields_count": found_fields,
            "still_missing_count": still_missing,
            "success_rate": found_fields / total_target_fields if total_target_fields > 0 else 0,
            "qa_patterns_detected": state.qa_patterns_detected,
            "qa_mappings_count": len(state.qa_mappings),
            "found_fields": [
                {
                    "field_name": field.field_name,
                    "extracted_value": field.extracted_value,
                    "confidence": field.confidence,
                    "reasoning": field.reasoning
                }
                for field in state.secondary_validation_state.found_fields
            ],
            "still_missing_fields": [
                field.field_name for field in state.secondary_validation_state.missing_fields
            ],
            "secondary_timestamp": state.secondary_timestamp
        }

    def generate_secondary_validation_report(self, state: SecondaryValidationState) -> str:
        """Generate comprehensive secondary validation report"""
        
        summary = self.get_secondary_validation_summary(state)
        
        report = f"""
# Secondary Validation Report

## 📊 Summary
- **Document ID**: {state.original_validation_state.document_id}
- **Uploaded File**: {state.uploaded_document.filename if state.uploaded_document else "No document uploaded"}
- **Target Missing Fields**: {summary['total_target_fields']}
- **Found Fields**: {summary['found_fields_count']}
- **Still Missing**: {summary['still_missing_count']}
- **Success Rate**: {summary['success_rate']:.1%}
- **Q&A Patterns Detected**: {state.qa_patterns_detected}
- **Q&A Mappings Found**: {len(state.qa_mappings)}

## ✅ Found Fields from Uploaded Document
"""
        
        for field in state.secondary_validation_state.found_fields:
            report += f"""
### {field.field_name}
- **Value**: {field.extracted_value or "N/A"}
- **Confidence**: {(field.confidence * 100):.1f}%
- **Reasoning**: {field.reasoning}
"""
        
        if state.secondary_validation_state.missing_fields:
            report += f"""
## ❌ Still Missing Fields
"""
            for field in state.secondary_validation_state.missing_fields:
                report += f"- {field.field_name}: {field.reasoning}\n"
        
        if state.qa_patterns_detected and state.qa_mappings:
            report += f"""
## 🔍 Q&A Pattern Analysis
The document contained question-answer patterns that were successfully mapped:
"""
            for field, answer in state.qa_mappings.items():
                report += f"- **{field}**: {answer}\n"
        
        report += f"""
## 🎯 Next Steps
1. Proceed to data consolidation with found fields
2. Include still missing fields in final report
3. Generate final_input.json

---
*Generated on: {state.secondary_timestamp}*
"""
        
        return report


# Example usage and testing
async def test_secondary_validation_agent():
    """Test the secondary validation agent with sample data"""
    
    # Create sample states
    from agents.validation_agent import ValidationState, ValidationResult, FieldStatus
    from agents.user_interaction_agent import UserInteractionState, UploadedDocument, UploadStatus
    
    # Sample original validation state
    sample_missing_fields = [
        ValidationResult(
            field_name="Seller",
            expected_value="Seller",
            status=FieldStatus.MISSING,
            reasoning="No seller information found"
        ),
        ValidationResult(
            field_name="Buyer", 
            expected_value="Buyer",
            status=FieldStatus.MISSING,
            reasoning="No buyer information found"
        )
    ]
    
    original_validation_state = ValidationState(
        document_id="test_doc_001",
        extracted_metadata={},
        expected_fields=[],
        found_fields=[],
        missing_fields=sample_missing_fields,
        document_structure=None,
        validation_timestamp=datetime.now().isoformat()
    )
    
    # Sample uploaded document
    uploaded_doc = UploadedDocument(
        file_id="test_upload_001",
        filename="additional_info.pdf",
        file_path="/path/to/uploaded/file.pdf",
        file_size=1024,
        upload_timestamp=datetime.now().isoformat(),
        status=UploadStatus.COMPLETED,
        extracted_text="Sample document with Seller: ABC Corp and Buyer: XYZ Inc",
        validation_result={"is_valid": True}
    )
    
    # Sample user interaction state
    user_interaction_state = UserInteractionState(
        question_filter_state=None,  # Would be set in real scenario
        user_response="yes",
        uploaded_document=uploaded_doc,
        upload_timestamp=datetime.now().isoformat(),
        processing_status="completed"
    )
    
    # Test secondary validation
    agent = SecondaryValidationAgent()
    state = await agent.validate_uploaded_document(user_interaction_state, original_validation_state)
    
    print("Secondary Validation Results:")
    summary = agent.get_secondary_validation_summary(state)
    print(f"Target fields: {summary['total_target_fields']}")
    print(f"Found fields: {summary['found_fields_count']}")
    print(f"Success rate: {summary['success_rate']:.1%}")
    print(f"Q&A patterns detected: {state.qa_patterns_detected}")
    
    return state


if __name__ == "__main__":
    asyncio.run(test_secondary_validation_agent()) 