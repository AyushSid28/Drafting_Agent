#!/usr/bin/env python3
"""
Data Consolidation Agent for Legal Document Processing
Merges original found fields with secondary validation results and creates final_input.json
"""

import asyncio
import json
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum

from pydantic import BaseModel, Field

from base_agent import BaseAgent
from agents.validation_agent import ValidationState, ValidationResult, FieldStatus
from agents.secondary_validation_agent import SecondaryValidationState


class ConsolidationStatus(Enum):
    """Status of data consolidation"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class FinalFieldData(BaseModel):
    """Model for final field data in consolidated output"""
    value: Any  # ✅ ALLOW RICH DATA (dict, str, int, etc.)
    confidence: float
    source: str  # "original" or "secondary"
    reasoning: str
    extraction_timestamp: str
    raw_data: Optional[Dict[str, Any]] = None  # ✅ STORE ORIGINAL RICH STRUCTURE


class ConsolidatedData(BaseModel):
    """Model for consolidated data"""
    document_id: str
    original_found_fields: Dict[str, FinalFieldData]
    secondary_found_fields: Dict[str, FinalFieldData]
    all_found_fields: Dict[str, FinalFieldData]
    still_missing_fields: List[str]
    consolidation_timestamp: str
    completion_rate: float
    total_fields: int
    found_fields_count: int


class DataConsolidationState(BaseModel):
    """State for data consolidation process"""
    original_validation_state: ValidationState
    secondary_validation_state: SecondaryValidationState
    consolidated_data: Optional[ConsolidatedData] = None
    final_input_path: Optional[str] = None
    consolidation_status: ConsolidationStatus = ConsolidationStatus.PENDING
    error_message: Optional[str] = None


class DataConsolidationAgent(BaseAgent):
    """
    Data Consolidation Agent for Legal Document Processing
    
    Responsibilities:
    1. Merge original found fields with secondary validation results
    2. Handle conflicts between original and secondary data
    3. Create comprehensive final_input.json
    4. Calculate completion rates and statistics
    5. Generate final reports
    """
    
    def __init__(self):
        super().__init__("data_consolidation_agent")
        self.logger = logging.getLogger(f"{__name__}.DataConsolidationAgent")
        
        # Create final_data directory
        self.final_data_dir = Path("final_data")
        self.final_data_dir.mkdir(parents=True, exist_ok=True)

    async def consolidate_data(self, original_validation_state: ValidationState,
                             secondary_validation_state: SecondaryValidationState) -> DataConsolidationState:
        """
        Consolidate original and secondary validation data
        
        Args:
            original_validation_state: Original validation state with found fields
            secondary_validation_state: Secondary validation state with additional found fields
            
        Returns:
            DataConsolidationState with consolidated data and final_input.json path
        """
        self.logger.info("Starting data consolidation")
        
        # Initialize consolidation state
        state = DataConsolidationState(
            original_validation_state=original_validation_state,
            secondary_validation_state=secondary_validation_state,
            consolidation_status=ConsolidationStatus.PROCESSING
        )
        
        try:
            # Step 1: Process original found fields
            original_found_fields = self._process_original_found_fields(original_validation_state)
            
            # Step 2: Process secondary found fields (handle case where secondary validation failed)
            try:
                self.logger.info(f"Secondary validation state: {len(secondary_validation_state.secondary_validation_state.found_fields)} found fields")
                self.logger.info(f"Secondary validation state: {len(secondary_validation_state.secondary_validation_state.missing_fields)} missing fields")
                self.logger.info(f"Q&A patterns detected: {secondary_validation_state.qa_patterns_detected}")
                self.logger.info(f"Q&A mappings: {len(secondary_validation_state.qa_mappings)}")
                
                secondary_found_fields = self._process_secondary_found_fields(secondary_validation_state)
            except Exception as e:
                self.logger.warning(f"Secondary validation processing failed, using empty fields: {str(e)}")
                secondary_found_fields = {}
            
            # Step 3: Merge fields and handle conflicts
            all_found_fields, still_missing_fields = self._merge_fields(
                original_found_fields, 
                secondary_found_fields,
                original_validation_state.expected_fields
            )
            
            # Step 4: Calculate statistics
            total_fields = len(original_validation_state.expected_fields)
            found_fields_count = len(all_found_fields)
            completion_rate = found_fields_count / total_fields if total_fields > 0 else 0
            
            # Step 5: Create consolidated data
            consolidated_data = ConsolidatedData(
                document_id=original_validation_state.document_id,
                original_found_fields=original_found_fields,
                secondary_found_fields=secondary_found_fields,
                all_found_fields=all_found_fields,
                still_missing_fields=still_missing_fields,
                consolidation_timestamp=datetime.now().isoformat(),
                completion_rate=completion_rate,
                total_fields=total_fields,
                found_fields_count=found_fields_count
            )
            
            state.consolidated_data = consolidated_data
            
            # Step 6: Generate final_input.json
            final_input_path = await self._generate_final_input_json(consolidated_data)
            state.final_input_path = final_input_path
            
            # Step 7: Update status
            state.consolidation_status = ConsolidationStatus.COMPLETED
            
            self.logger.info(f"Data consolidation completed: {found_fields_count}/{total_fields} fields found ({completion_rate:.1%})")
            return state
            
        except Exception as e:
            self.logger.error(f"Data consolidation failed: {str(e)}")
            state.consolidation_status = ConsolidationStatus.FAILED
            state.error_message = str(e)
            raise

    def _process_original_found_fields(self, validation_state: ValidationState) -> Dict[str, FinalFieldData]:
        """Process original found fields into standardized format"""
        
        original_fields = {}
        
        for field in validation_state.found_fields:
            # Try to parse JSON if it's a rich structure
            rich_data = None
            final_value = field.extracted_value or ""
            
            if isinstance(field.extracted_value, str) and field.extracted_value.startswith('{'):
                try:
                    import json
                    rich_data = json.loads(field.extracted_value)
                    final_value = rich_data  # ✅ USE RICH STRUCTURE AS VALUE
                except json.JSONDecodeError:
                    final_value = field.extracted_value
            
            original_fields[field.field_name] = FinalFieldData(
                value=final_value,  # ✅ CAN BE DICT OR STRING
                confidence=field.confidence,
                source="original",
                reasoning=field.reasoning,
                extraction_timestamp=validation_state.validation_timestamp,
                raw_data=rich_data  # ✅ PRESERVE ORIGINAL STRUCTURE
            )
        
        return original_fields

    def _process_secondary_found_fields(self, secondary_state: SecondaryValidationState) -> Dict[str, FinalFieldData]:
        """Process secondary found fields into standardized format"""
        
        secondary_fields = {}
        
        # Debug logging
        self.logger.info(f"Processing secondary found fields: {len(secondary_state.secondary_validation_state.found_fields)} fields")
        self.logger.info(f"Q&A patterns detected: {secondary_state.qa_patterns_detected}")
        self.logger.info(f"Q&A mappings: {len(secondary_state.qa_mappings)} mappings")
        
        # Process regular found fields
        for field in secondary_state.secondary_validation_state.found_fields:
            # Determine source based on reasoning
            source = "secondary_qa" if "Q&A pattern" in field.reasoning else "secondary"
            
            # Try to parse JSON if it's a rich structure
            rich_data = None
            final_value = field.extracted_value or ""
            
            if isinstance(field.extracted_value, str) and field.extracted_value.startswith('{'):
                try:
                    import json
                    rich_data = json.loads(field.extracted_value)
                    final_value = rich_data  # ✅ USE RICH STRUCTURE AS VALUE
                except json.JSONDecodeError:
                    final_value = field.extracted_value
            
            secondary_fields[field.field_name] = FinalFieldData(
                value=final_value,  # ✅ CAN BE DICT OR STRING
                confidence=field.confidence,
                source=source,
                reasoning=field.reasoning,
                extraction_timestamp=secondary_state.secondary_timestamp,
                raw_data=rich_data  # ✅ PRESERVE ORIGINAL STRUCTURE
            )
            self.logger.info(f"Processed secondary field: {field.field_name} = {field.extracted_value}")
        
        # Process Q&A mappings if detected (as backup)
        if secondary_state.qa_patterns_detected and secondary_state.qa_mappings:
            self.logger.info(f"Processing Q&A mappings in consolidation: {len(secondary_state.qa_mappings)} mappings found")
            
            for field_name, value in secondary_state.qa_mappings.items():
                if field_name not in secondary_fields:  # Don't override existing fields
                    secondary_fields[field_name] = FinalFieldData(
                        value=str(value),
                        confidence=0.95,  # High confidence for direct Q&A mapping
                        source="secondary_qa",
                        reasoning=f"Directly mapped from Q&A pattern: '{field_name}' found in uploaded document",
                        extraction_timestamp=secondary_state.secondary_timestamp
                    )
                    self.logger.info(f"Added Q&A mapping to consolidation: {field_name} = {value}")
        
        self.logger.info(f"Total secondary fields processed: {len(secondary_fields)}")
        return secondary_fields

    def _merge_fields(self, original_fields: Dict[str, FinalFieldData], 
                     secondary_fields: Dict[str, FinalFieldData],
                     expected_fields: List[str]) -> Tuple[Dict[str, FinalFieldData], List[str]]:
        """Merge original and secondary fields, handling conflicts"""
        
        self.logger.info(f"Merging fields: {len(original_fields)} original, {len(secondary_fields)} secondary, {len(expected_fields)} expected")
        
        all_found_fields = original_fields.copy()
        still_missing_fields = []
        
        # First, add ALL secondary fields (including Q&A mappings)
        for field_name, secondary_field in secondary_fields.items():
            original_field = original_fields.get(field_name)
            
            if original_field and secondary_field:
                # Conflict: both sources found the field
                # ✅ PRIORITIZE RICH PRIMARY DATA OVER SECONDARY Q&A PATTERNS
                if original_field.raw_data and not secondary_field.raw_data:
                    # Primary has rich structure, secondary doesn't - prefer primary
                    self.logger.info(f"Field '{field_name}': Primary preferred (has rich structure)")
                elif secondary_field.confidence > original_field.confidence + 0.1:  # ✅ HIGHER THRESHOLD
                    # Only prefer secondary if significantly more confident
                    all_found_fields[field_name] = secondary_field
                    self.logger.info(f"Field '{field_name}': Secondary source preferred (confidence: {secondary_field.confidence:.2f} vs {original_field.confidence:.2f})")
                else:
                    # Default to primary (original extraction is usually better)
                    self.logger.info(f"Field '{field_name}': Primary source preferred (confidence: {original_field.confidence:.2f} vs {secondary_field.confidence:.2f})")
            elif secondary_field and not original_field:
                # Only secondary found it (including Q&A mappings)
                all_found_fields[field_name] = secondary_field
                self.logger.info(f"Field '{field_name}': Found only in secondary validation")
        
        # Then, check which expected fields are still missing
        for field_name in expected_fields:
            if field_name not in all_found_fields:
                still_missing_fields.append(field_name)
                self.logger.info(f"Field '{field_name}': Still missing after both validations")
        
        self.logger.info(f"Merge complete: {len(all_found_fields)} total fields, {len(still_missing_fields)} still missing")
        return all_found_fields, still_missing_fields

    async def _generate_final_input_json(self, consolidated_data: ConsolidatedData) -> str:
        """Generate final_input.json file"""
        
        # Count Q&A fields
        qa_fields = {name: data for name, data in consolidated_data.secondary_found_fields.items() if data.source == "secondary_qa"}
        
        # Create comprehensive final input structure
        final_input = {
            "document_id": consolidated_data.document_id,
            "consolidation_timestamp": consolidated_data.consolidation_timestamp,
            "completion_rate": consolidated_data.completion_rate,
            "total_fields": consolidated_data.total_fields,
            "found_fields_count": consolidated_data.found_fields_count,
            "still_missing_count": len(consolidated_data.still_missing_fields),
            
            # All found fields with detailed information
            "found_fields": {
                field_name: {
                    "value": field_data.value,
                    "confidence": field_data.confidence,
                    "source": field_data.source,
                    "reasoning": field_data.reasoning,
                    "extraction_timestamp": field_data.extraction_timestamp,
                    "raw_data": field_data.raw_data  # ✅ INCLUDE RICH STRUCTURE
                }
                for field_name, field_data in consolidated_data.all_found_fields.items()
            },
            
            # Still missing fields
            "still_missing_fields": consolidated_data.still_missing_fields,
            
            # Source breakdown
            "source_breakdown": {
                "original_source": {
                    field_name: field_data.value
                    for field_name, field_data in consolidated_data.original_found_fields.items()
                },
                "secondary_source": {
                    field_name: field_data.value
                    for field_name, field_data in consolidated_data.secondary_found_fields.items()
                }
            },
            
            # Q&A Detection Information
            "qa_detection": {
                "patterns_detected": len(qa_fields) > 0,
                "mappings_found": len(qa_fields),
                "qa_mappings": {
                    field_name: field_data.value
                    for field_name, field_data in qa_fields.items()
                }
            },
            
            # Statistics
            "statistics": {
                "original_found_count": len(consolidated_data.original_found_fields),
                "secondary_found_count": len(consolidated_data.secondary_found_fields),
                "qa_found_count": len(qa_fields),
                "total_found_count": consolidated_data.found_fields_count,
                "completion_percentage": consolidated_data.completion_rate * 100,
                "missing_percentage": (1 - consolidated_data.completion_rate) * 100
            }
        }
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"final_input_{consolidated_data.document_id}_{timestamp}.json"
        file_path = self.final_data_dir / filename
        
        # Write to file
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(final_input, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"Final input JSON generated: {file_path}")
        self.logger.info(f"Q&A fields included: {len(qa_fields)}")
        return str(file_path)

    def get_consolidation_summary(self, state: DataConsolidationState) -> Dict[str, Any]:
        """Get summary of consolidation results"""
        
        if not state.consolidated_data:
            return {"error": "No consolidated data available"}
        
        data = state.consolidated_data
        
        return {
            "document_id": data.document_id,
            "completion_rate": data.completion_rate,
            "total_fields": data.total_fields,
            "found_fields_count": data.found_fields_count,
            "still_missing_count": len(data.still_missing_fields),
            "original_found_count": len(data.original_found_fields),
            "secondary_found_count": len(data.secondary_found_fields),
            "final_input_path": state.final_input_path,
            "consolidation_status": state.consolidation_status.value,
            "consolidation_timestamp": data.consolidation_timestamp
        }

    def generate_consolidation_report(self, state: DataConsolidationState) -> str:
        """Generate comprehensive consolidation report"""
        
        if not state.consolidated_data:
            return f"""
# Data Consolidation Report

## ❌ Error
- **Status**: {state.consolidation_status.value}
- **Error**: {state.error_message or "Unknown error"}

---
*Generated on: {datetime.now().isoformat()}*
"""
        
        data = state.consolidated_data
        
        report = f"""
# Data Consolidation Report

## 📊 Summary
- **Document ID**: {data.document_id}
- **Completion Rate**: {data.completion_rate:.1%}
- **Total Fields**: {data.total_fields}
- **Found Fields**: {data.found_fields_count}
- **Still Missing**: {len(data.still_missing_fields)}
- **Final Input Path**: {state.final_input_path}

## 📈 Source Breakdown
- **Original Source**: {len(data.original_found_fields)} fields
- **Secondary Source**: {len(data.secondary_found_fields)} fields
- **Total Found**: {data.found_fields_count} fields

## ✅ Found Fields
"""
        
        # Group fields by source
        original_fields = [name for name, field in data.all_found_fields.items() 
                         if field.source == "original"]
        secondary_fields = [name for name, field in data.all_found_fields.items() 
                          if field.source == "secondary"]
        
        if original_fields:
            report += f"""
### Original Source ({len(original_fields)} fields)
"""
            for field_name in original_fields:
                field_data = data.all_found_fields[field_name]
                report += f"- **{field_name}**: {field_data.value} (confidence: {field_data.confidence:.1%})\n"
        
        if secondary_fields:
            report += f"""
### Secondary Source ({len(secondary_fields)} fields)
"""
            for field_name in secondary_fields:
                field_data = data.all_found_fields[field_name]
                report += f"- **{field_name}**: {field_data.value} (confidence: {field_data.confidence:.1%})\n"
        
        if data.still_missing_fields:
            report += f"""
## ❌ Still Missing Fields ({len(data.still_missing_fields)})
"""
            for field_name in data.still_missing_fields:
                report += f"- {field_name}\n"
        
        report += f"""
## 🎯 Final Output
- **File**: {state.final_input_path}
- **Status**: {state.consolidation_status.value}
- **Generated**: {data.consolidation_timestamp}

---
*Generated on: {datetime.now().isoformat()}*
"""
        
        return report

    def get_final_input_data(self, state: DataConsolidationState) -> Dict[str, Any]:
        """Get the final input data structure for downstream processing"""
        
        if not state.consolidated_data:
            raise ValueError("No consolidated data available")
        
        data = state.consolidated_data
        
        return {
            "document_id": data.document_id,
            "found_fields": {
                field_name: field_data.value
                for field_name, field_data in data.all_found_fields.items()
            },
            "field_details": {
                field_name: {
                    "value": field_data.value,
                    "confidence": field_data.confidence,
                    "source": field_data.source,
                    "reasoning": field_data.reasoning
                }
                for field_name, field_data in data.all_found_fields.items()
            },
            "missing_fields": data.still_missing_fields,
            "completion_rate": data.completion_rate,
            "consolidation_timestamp": data.consolidation_timestamp
        }


# Example usage and testing
async def test_data_consolidation_agent():
    """Test the data consolidation agent with sample data"""
    
    # Create sample validation states
    from agents.validation_agent import ValidationState, ValidationResult, FieldStatus
    from agents.secondary_validation_agent import SecondaryValidationState
    
    # Sample original validation state
    original_found_fields = [
        ValidationResult(
            field_name="Enterprise Value / Price",
            expected_value="Enterprise Value / Price",
            extracted_value="$10,000,000",
            confidence=0.95,
            status=FieldStatus.FOUND,
            reasoning="Found in original document"
        )
    ]
    
    original_missing_fields = [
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
        expected_fields=["Enterprise Value / Price", "Seller", "Buyer"],
        found_fields=original_found_fields,
        missing_fields=original_missing_fields,
        document_structure=None,
        validation_timestamp=datetime.now().isoformat()
    )
    
    # Sample secondary validation state
    secondary_found_fields = [
        ValidationResult(
            field_name="Seller",
            expected_value="Seller",
            extracted_value="ABC Corporation",
            confidence=0.90,
            status=FieldStatus.FOUND,
            reasoning="Found in uploaded document"
        )
    ]
    
    secondary_missing_fields = [
        ValidationResult(
            field_name="Buyer",
            expected_value="Buyer",
            status=FieldStatus.MISSING,
            reasoning="Still missing after secondary validation"
        )
    ]
    
    # Create mock secondary validation state
    secondary_validation_state = SecondaryValidationState(
        original_validation_state=original_validation_state,
        user_interaction_state=None,  # Would be set in real scenario
        uploaded_document=None,  # Would be set in real scenario
        target_missing_fields=["Seller", "Buyer"],
        secondary_extracted_metadata={},
        secondary_validation_state=ValidationState(
            document_id="test_doc_001_secondary",
            extracted_metadata={},
            expected_fields=["Seller", "Buyer"],
            found_fields=secondary_found_fields,
            missing_fields=secondary_missing_fields,
            document_structure=None,
            validation_timestamp=datetime.now().isoformat()
        ),
        secondary_timestamp=datetime.now().isoformat()
    )
    
    # Test data consolidation
    agent = DataConsolidationAgent()
    state = await agent.consolidate_data(original_validation_state, secondary_validation_state)
    
    print("Data Consolidation Results:")
    summary = agent.get_consolidation_summary(state)
    print(f"Completion rate: {summary['completion_rate']:.1%}")
    print(f"Found fields: {summary['found_fields_count']}/{summary['total_fields']}")
    print(f"Final input path: {summary['final_input_path']}")
    
    return state


if __name__ == "__main__":
    asyncio.run(test_data_consolidation_agent()) 