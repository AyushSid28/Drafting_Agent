"""
Template Store System for Legal Drafting
Comprehensive repository for document and clause templates with management capabilities
"""

import json
import logging
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class DocumentType(Enum):
    """Supported document types"""
    SPA = "share_purchase_agreement"
    SAFE = "safe"
    TERM_SHEET = "term_sheet"
    NDA = "nda"
    EMPLOYMENT = "employment_agreement"
    SERVICE = "service_agreement"


class ComplexityLevel(Enum):
    """Document complexity levels"""
    SIMPLE = "simple"
    STANDARD = "standard"
    COMPLEX = "complex"


class RiskLevel(Enum):
    """Risk levels for clauses"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class DocumentTemplate:
    """Document template with comprehensive metadata"""
    template_id: str
    name: str
    document_type: DocumentType
    jurisdiction: str
    complexity_level: ComplexityLevel
    content: str
    
    # Metadata
    source: str = "Internal"
    created_by: str = "System"
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    version: str = "1.0"
    
    # Characteristics
    persona_alignment: str = "balanced"  # founder_friendly, investor_friendly, balanced
    use_cases: List[str] = field(default_factory=list)
    key_features: List[str] = field(default_factory=list)
    variables: List[str] = field(default_factory=list)
    
    # Quality metrics
    usage_frequency: int = 0
    success_rate: float = 0.0
    quality_rating: float = 0.0
    
    # Risk factors
    risk_factors: List[str] = field(default_factory=list)
    compliance_notes: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        result = asdict(self)
        result['document_type'] = self.document_type.value
        result['complexity_level'] = self.complexity_level.value
        result['created_at'] = self.created_at.isoformat()
        result['updated_at'] = self.updated_at.isoformat()
        return result


@dataclass
class ClauseTemplate:
    """Clause template with legal context"""
    clause_id: str
    name: str
    document_types: List[DocumentType]
    content: str
    
    # Classification
    category: str  # purchase_sale, indemnification, etc.
    risk_level: RiskLevel
    complexity_level: ComplexityLevel
    
    # Context
    jurisdiction: str = "General"
    precedent_citations: List[str] = field(default_factory=list)
    variables: List[str] = field(default_factory=list)
    
    # Usage
    usage_frequency: int = 0
    success_rate: float = 0.0
    customization_notes: List[str] = field(default_factory=list)
    
    # Risk management
    risk_notes: List[str] = field(default_factory=list)
    alternative_versions: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        result = asdict(self)
        result['document_types'] = [dt.value for dt in self.document_types]
        result['risk_level'] = self.risk_level.value
        result['complexity_level'] = self.complexity_level.value
        return result


class TemplateStore:
    """Comprehensive template management system"""
    
    def __init__(self):
        self.document_templates: Dict[str, DocumentTemplate] = {}
        self.clause_templates: Dict[str, ClauseTemplate] = {}
        self.logger = logging.getLogger(f"{__name__}.TemplateStore")
        
        # Initialize with default templates
        self._initialize_default_templates()
        
        self.logger.info(f"TemplateStore initialized with {len(self.document_templates)} document templates "
                        f"and {len(self.clause_templates)} clause templates")
    
    def _initialize_default_templates(self):
        """Initialize the store with default templates"""
        
        # SPA Templates
        cooley_spa = DocumentTemplate(
            template_id="cooley_spa_standard",
            name="Cooley Standard SPA",
            document_type=DocumentType.SPA,
            jurisdiction="Delaware",
            complexity_level=ComplexityLevel.COMPLEX,
            content=self._get_cooley_spa_template(),
            source="Cooley LLP",
            persona_alignment="balanced",
            use_cases=["$1M - $50M technology transactions", "Series A/B funding"],
            key_features=["Comprehensive representations", "Standard indemnification", "Delaware law"],
            variables=["PURCHASE_PRICE", "SHARES_QUANTITY", "COMPANY_NAME", "CLOSING_DATE"],
            risk_factors=["Broad representations", "Standard survival periods"],
            compliance_notes=["Delaware corporate law compliant", "SEC considerations for public companies"]
        )
        
        yc_spa = DocumentTemplate(
            template_id="yc_simple_spa",
            name="Y Combinator Simple SPA",
            document_type=DocumentType.SPA,
            jurisdiction="Delaware",
            complexity_level=ComplexityLevel.STANDARD,
            content=self._get_yc_spa_template(),
            source="Y Combinator",
            persona_alignment="founder_friendly",
            use_cases=["$100K - $5M early-stage transactions", "Startup acquisitions"],
            key_features=["Streamlined terms", "Founder protections", "Simplified process"],
            variables=["PURCHASE_PRICE", "SHARES_QUANTITY", "COMPANY_NAME"],
            risk_factors=["Limited buyer protections", "Shorter survival periods"],
            compliance_notes=["Startup-friendly provisions", "Limited regulatory complexity"]
        )
        
        # SAFE Template
        yc_safe = DocumentTemplate(
            template_id="yc_safe_standard",
            name="Y Combinator SAFE",
            document_type=DocumentType.SAFE,
            jurisdiction="General",
            complexity_level=ComplexityLevel.SIMPLE,
            content=self._get_yc_safe_template(),
            source="Y Combinator",
            persona_alignment="founder_friendly",
            use_cases=["$25K - $2M seed funding", "Pre-seed rounds"],
            key_features=["Post-money valuation cap", "Conversion provisions", "Simple structure"],
            variables=["INVESTMENT_AMOUNT", "VALUATION_CAP", "DISCOUNT_RATE"],
            risk_factors=["Dilution for founders", "Conversion complexity"],
            compliance_notes=["Securities law considerations", "State blue sky laws"]
        )
        
        # Term Sheet Template
        nvca_term_sheet = DocumentTemplate(
            template_id="nvca_series_a",
            name="NVCA Series A Term Sheet",
            document_type=DocumentType.TERM_SHEET,
            jurisdiction="Delaware",
            complexity_level=ComplexityLevel.STANDARD,
            content=self._get_nvca_term_sheet_template(),
            source="NVCA",
            persona_alignment="balanced",
            use_cases=["$1M - $20M Series A rounds", "Institutional VC funding"],
            key_features=["Standard VC terms", "Liquidation preferences", "Board composition"],
            variables=["INVESTMENT_AMOUNT", "VALUATION", "LIQUIDATION_PREFERENCE"],
            risk_factors=["Complex liquidation preferences", "Anti-dilution provisions"],
            compliance_notes=["VC standard practices", "Fiduciary duty considerations"]
        )
        
        # NDA Template
        mutual_nda = DocumentTemplate(
            template_id="mutual_nda_standard",
            name="Mutual NDA - Standard Form",
            document_type=DocumentType.NDA,
            jurisdiction="General",
            complexity_level=ComplexityLevel.SIMPLE,
            content=self._get_mutual_nda_template(),
            source="Standard Form",
            persona_alignment="balanced",
            use_cases=["Business discussions", "Partnership negotiations", "Due diligence"],
            key_features=["Mutual obligations", "Standard exclusions", "Reasonable term"],
            variables=["PARTY_A", "PARTY_B", "DURATION", "JURISDICTION"],
            risk_factors=["Broad definition of confidential information"],
            compliance_notes=["Standard confidentiality protections"]
        )
        
        # Add document templates
        for template in [cooley_spa, yc_spa, yc_safe, nvca_term_sheet, mutual_nda]:
            self.document_templates[template.template_id] = template
        
        # Initialize clause templates
        self._initialize_clause_templates()
    
    def _initialize_clause_templates(self):
        """Initialize clause templates"""
        
        # SPA Clauses
        purchase_sale_clause = ClauseTemplate(
            clause_id="spa_purchase_sale",
            name="Purchase and Sale of Shares",
            document_types=[DocumentType.SPA],
            content=self._get_purchase_sale_clause(),
            category="purchase_sale",
            risk_level=RiskLevel.MEDIUM,
            complexity_level=ComplexityLevel.STANDARD,
            variables=["SHARES_QUANTITY", "SHARE_CLASS", "COMPANY_NAME"],
            customization_notes=["Adjust share class based on transaction", "Include restrictions if needed"],
            risk_notes=["Ensure proper share authorization", "Verify seller ownership"]
        )
        
        indemnification_clause = ClauseTemplate(
            clause_id="spa_indemnification",
            name="Indemnification Provisions",
            document_types=[DocumentType.SPA],
            content=self._get_indemnification_clause(),
            category="indemnification",
            risk_level=RiskLevel.HIGH,
            complexity_level=ComplexityLevel.COMPLEX,
            variables=["INDEMNITY_THRESHOLD", "INDEMNITY_CAP", "SURVIVAL_PERIOD"],
            customization_notes=["Adjust caps based on transaction size", "Consider basket/threshold amounts"],
            risk_notes=["Significant financial exposure", "Survival period implications"],
            alternative_versions=["founder_friendly_indemnification", "buyer_protective_indemnification"]
        )
        
        # SAFE Clauses
        valuation_cap_clause = ClauseTemplate(
            clause_id="safe_valuation_cap",
            name="Valuation Cap",
            document_types=[DocumentType.SAFE],
            content=self._get_valuation_cap_clause(),
            category="conversion",
            risk_level=RiskLevel.MEDIUM,
            complexity_level=ComplexityLevel.STANDARD,
            variables=["VALUATION_CAP"],
            customization_notes=["Set based on company stage and negotiation"],
            risk_notes=["Impacts founder dilution", "Key economic term"]
        )
        
        # Add clause templates
        for clause in [purchase_sale_clause, indemnification_clause, valuation_cap_clause]:
            self.clause_templates[clause.clause_id] = clause
    
    # Document Template Methods
    def add_document_template(self, template: DocumentTemplate) -> bool:
        """Add new document template"""
        try:
            if template.template_id in self.document_templates:
                self.logger.warning(f"Template {template.template_id} already exists, updating")
            
            self.document_templates[template.template_id] = template
            self.logger.info(f"Added document template: {template.name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to add document template: {str(e)}")
            return False
    
    def get_document_template(self, template_id: str) -> Optional[DocumentTemplate]:
        """Get document template by ID"""
        return self.document_templates.get(template_id)
    
    def get_document_templates_by_type(self, document_type: DocumentType) -> List[DocumentTemplate]:
        """Get all templates for a document type"""
        return [template for template in self.document_templates.values() 
                if template.document_type == document_type]
    
    def search_document_templates(self, **criteria) -> List[DocumentTemplate]:
        """Search document templates by criteria"""
        results = list(self.document_templates.values())
        
        if 'document_type' in criteria:
            doc_type = criteria['document_type']
            if isinstance(doc_type, str):
                doc_type = DocumentType(doc_type)
            results = [t for t in results if t.document_type == doc_type]
        
        if 'jurisdiction' in criteria:
            jurisdiction = criteria['jurisdiction']
            results = [t for t in results if jurisdiction.lower() in t.jurisdiction.lower()]
        
        if 'complexity_level' in criteria:
            complexity = criteria['complexity_level']
            if isinstance(complexity, str):
                complexity = ComplexityLevel(complexity)
            results = [t for t in results if t.complexity_level == complexity]
        
        if 'persona_alignment' in criteria:
            persona = criteria['persona_alignment']
            results = [t for t in results if t.persona_alignment == persona]
        
        return results
    
    # Clause Template Methods
    def add_clause_template(self, clause: ClauseTemplate) -> bool:
        """Add new clause template"""
        try:
            if clause.clause_id in self.clause_templates:
                self.logger.warning(f"Clause {clause.clause_id} already exists, updating")
            
            self.clause_templates[clause.clause_id] = clause
            self.logger.info(f"Added clause template: {clause.name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to add clause template: {str(e)}")
            return False
    
    def get_clause_template(self, clause_id: str) -> Optional[ClauseTemplate]:
        """Get clause template by ID"""
        return self.clause_templates.get(clause_id)
    
    def get_clause_templates_by_document_type(self, document_type: DocumentType) -> List[ClauseTemplate]:
        """Get all clause templates for a document type"""
        return [clause for clause in self.clause_templates.values() 
                if document_type in clause.document_types]
    
    def search_clause_templates(self, **criteria) -> List[ClauseTemplate]:
        """Search clause templates by criteria"""
        results = list(self.clause_templates.values())
        
        if 'document_type' in criteria:
            doc_type = criteria['document_type']
            if isinstance(doc_type, str):
                doc_type = DocumentType(doc_type)
            results = [c for c in results if doc_type in c.document_types]
        
        if 'category' in criteria:
            category = criteria['category']
            results = [c for c in results if c.category == category]
        
        if 'risk_level' in criteria:
            risk_level = criteria['risk_level']
            if isinstance(risk_level, str):
                risk_level = RiskLevel(risk_level)
            results = [c for c in results if c.risk_level == risk_level]
        
        if 'complexity_level' in criteria:
            complexity = criteria['complexity_level']
            if isinstance(complexity, str):
                complexity = ComplexityLevel(complexity)
            results = [c for c in results if c.complexity_level == complexity]
        
        return results
    
    # Analytics and Management
    def get_template_statistics(self) -> Dict[str, Any]:
        """Get comprehensive template statistics"""
        doc_stats = {
            'total_documents': len(self.document_templates),
            'by_type': {},
            'by_complexity': {},
            'by_jurisdiction': {},
            'by_persona': {}
        }
        
        for template in self.document_templates.values():
            # By type
            doc_type = template.document_type.value
            doc_stats['by_type'][doc_type] = doc_stats['by_type'].get(doc_type, 0) + 1
            
            # By complexity
            complexity = template.complexity_level.value
            doc_stats['by_complexity'][complexity] = doc_stats['by_complexity'].get(complexity, 0) + 1
            
            # By jurisdiction
            jurisdiction = template.jurisdiction
            doc_stats['by_jurisdiction'][jurisdiction] = doc_stats['by_jurisdiction'].get(jurisdiction, 0) + 1
            
            # By persona
            persona = template.persona_alignment
            doc_stats['by_persona'][persona] = doc_stats['by_persona'].get(persona, 0) + 1
        
        clause_stats = {
            'total_clauses': len(self.clause_templates),
            'by_category': {},
            'by_risk_level': {},
            'by_complexity': {}
        }
        
        for clause in self.clause_templates.values():
            # By category
            category = clause.category
            clause_stats['by_category'][category] = clause_stats['by_category'].get(category, 0) + 1
            
            # By risk level
            risk_level = clause.risk_level.value
            clause_stats['by_risk_level'][risk_level] = clause_stats['by_risk_level'].get(risk_level, 0) + 1
            
            # By complexity
            complexity = clause.complexity_level.value
            clause_stats['by_complexity'][complexity] = clause_stats['by_complexity'].get(complexity, 0) + 1
        
        return {
            'document_templates': doc_stats,
            'clause_templates': clause_stats,
            'last_updated': datetime.now().isoformat()
        }
    
    def export_templates(self, format: str = "json") -> Union[str, Dict[str, Any]]:
        """Export all templates in specified format"""
        if format.lower() == "json":
            export_data = {
                'document_templates': {tid: template.to_dict() 
                                     for tid, template in self.document_templates.items()},
                'clause_templates': {cid: clause.to_dict() 
                                   for cid, clause in self.clause_templates.items()},
                'export_timestamp': datetime.now().isoformat(),
                'version': "1.0"
            }
            return json.dumps(export_data, indent=2)
        else:
            raise ValueError(f"Unsupported export format: {format}")
    
    def import_templates(self, data: Union[str, Dict[str, Any]], format: str = "json") -> bool:
        """Import templates from data"""
        try:
            if format.lower() == "json":
                if isinstance(data, str):
                    import_data = json.loads(data)
                else:
                    import_data = data
                
                # Import document templates
                doc_templates = import_data.get('document_templates', {})
                for template_data in doc_templates.values():
                    # Convert back to objects
                    template_data['document_type'] = DocumentType(template_data['document_type'])
                    template_data['complexity_level'] = ComplexityLevel(template_data['complexity_level'])
                    template_data['created_at'] = datetime.fromisoformat(template_data['created_at'])
                    template_data['updated_at'] = datetime.fromisoformat(template_data['updated_at'])
                    
                    template = DocumentTemplate(**template_data)
                    self.add_document_template(template)
                
                # Import clause templates
                clause_templates = import_data.get('clause_templates', {})
                for clause_data in clause_templates.values():
                    # Convert back to objects
                    clause_data['document_types'] = [DocumentType(dt) for dt in clause_data['document_types']]
                    clause_data['risk_level'] = RiskLevel(clause_data['risk_level'])
                    clause_data['complexity_level'] = ComplexityLevel(clause_data['complexity_level'])
                    
                    clause = ClauseTemplate(**clause_data)
                    self.add_clause_template(clause)
                
                self.logger.info("Successfully imported templates")
                return True
            else:
                raise ValueError(f"Unsupported import format: {format}")
                
        except Exception as e:
            self.logger.error(f"Failed to import templates: {str(e)}")
            return False
    
    # Template Content Methods (These would be expanded with actual legal content)
    def _get_cooley_spa_template(self) -> str:
        return """# SHARE PURCHASE AGREEMENT

**PARTIES:** This Share Purchase Agreement ("Agreement") is entered into on [CLOSING_DATE] between:

**SELLER:** [SELLER_NAME]
**PURCHASER:** [PURCHASER_NAME]

## 1. PURCHASE AND SALE OF SHARES
Subject to the terms hereof, Seller agrees to sell to Purchaser, and Purchaser agrees to purchase from Seller, [SHARES_QUANTITY] shares of [SHARE_CLASS] of [COMPANY_NAME] for $[PURCHASE_PRICE].

## 2. REPRESENTATIONS AND WARRANTIES
Seller represents and warrants that: (a) Seller has good title to the Shares; (b) the Shares are free and clear of all liens; and (c) Seller has full authority to enter into this Agreement.

## 3. INDEMNIFICATION
Seller shall indemnify Purchaser against losses arising from breaches of representations and warranties, subject to a deductible of $[INDEMNITY_THRESHOLD] and a cap of $[INDEMNITY_CAP].

## 4. CLOSING
The closing shall occur on [CLOSING_DATE] upon satisfaction of all conditions precedent.

**GOVERNING LAW:** Delaware

---
*Cooley LLP Standard Form - [GENERATION_DATE]*"""
    
    def _get_yc_spa_template(self) -> str:
        return """# SIMPLE SHARE PURCHASE AGREEMENT

This Agreement is between [SELLER_NAME] and [PURCHASER_NAME].

## SALE OF SHARES
Seller sells [SHARES_QUANTITY] shares of [COMPANY_NAME] to Purchaser for $[PURCHASE_PRICE].

## BASIC WARRANTIES
Seller owns the shares and can sell them. No major problems with the company.

## PAYMENT
Payment due at closing on [CLOSING_DATE].

**Law:** Delaware
**Disputes:** Arbitration in San Francisco

---
*Y Combinator Simple Form - [GENERATION_DATE]*"""
    
    def _get_yc_safe_template(self) -> str:
        return """# SIMPLE AGREEMENT FOR FUTURE EQUITY

**Company:** [COMPANY_NAME]
**Investor:** [INVESTOR_NAME]

## INVESTMENT
$[INVESTMENT_AMOUNT] for future equity.

## VALUATION CAP
$[VALUATION_CAP] post-money valuation cap.

## DISCOUNT
[DISCOUNT_RATE]% discount on next qualified financing.

## CONVERSION
Converts to equity on qualified financing or change of control.

---
*Y Combinator SAFE - [GENERATION_DATE]*"""
    
    def _get_nvca_term_sheet_template(self) -> str:
        return """# SERIES A PREFERRED STOCK TERM SHEET

**Company:** [COMPANY_NAME]
**Investment:** $[INVESTMENT_AMOUNT]

## TERMS
- **Valuation:** $[PRE_MONEY_VALUATION] pre-money
- **Liquidation:** [LIQUIDATION_MULTIPLE]x non-participating preferred
- **Dividend:** 8% cumulative
- **Anti-dilution:** Weighted average broad-based

## GOVERNANCE
- **Board:** [BOARD_COMPOSITION]
- **Voting:** Protective provisions standard

---
*NVCA Model - [GENERATION_DATE]*"""
    
    def _get_mutual_nda_template(self) -> str:
        return """# MUTUAL NON-DISCLOSURE AGREEMENT

**Parties:** [PARTY_A] and [PARTY_B]

## CONFIDENTIAL INFORMATION
All non-public information exchanged between the parties.

## OBLIGATIONS
- Keep information confidential
- Use only for evaluation purposes
- Return upon termination

## TERM
[DURATION] years from date of disclosure.

**Governing Law:** [JURISDICTION]

---
*Standard Mutual NDA - [GENERATION_DATE]*"""
    
    def _get_purchase_sale_clause(self) -> str:
        return """## PURCHASE AND SALE OF SHARES

Subject to the terms and conditions of this Agreement, at the Closing, Seller agrees to sell, assign, transfer and deliver to Purchaser, and Purchaser agrees to purchase and acquire from Seller, [SHARES_QUANTITY] shares of [SHARE_CLASS] stock of [COMPANY_NAME] (the "Shares") for the Purchase Price set forth below."""
    
    def _get_indemnification_clause(self) -> str:
        return """## INDEMNIFICATION

Seller agrees to indemnify, defend and hold harmless Purchaser from and against any and all losses arising out of or resulting from any breach of any representation, warranty, covenant or agreement of Seller contained in this Agreement, subject to the following limitations: (a) no indemnification unless aggregate losses exceed $[INDEMNITY_THRESHOLD]; and (b) total indemnification shall not exceed $[INDEMNITY_CAP]. Indemnification obligations shall survive for [SURVIVAL_PERIOD] months."""
    
    def _get_valuation_cap_clause(self) -> str:
        return """## VALUATION CAP

If the company issues equity securities in a Qualified Financing before the conversion of this SAFE, the conversion price shall be the lower of: (1) the price per share of the securities sold in the Qualified Financing; or (2) the price per share based on a post-money valuation of $[VALUATION_CAP]."""


# Global template store instance
global_template_store = TemplateStore()


def get_template_store() -> TemplateStore:
    """Get the global template store instance"""
    return global_template_store 