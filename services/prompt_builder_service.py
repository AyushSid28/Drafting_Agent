from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class StructuredContext(BaseModel):
    loi_analysis: Dict[str, Any] = Field(default_factory=dict)
    clean_fields: Dict[str, Any] = Field(default_factory=dict)
    transaction_context: Dict[str, Any] = Field(default_factory=dict)
    legal_themes: List[str] = Field(default_factory=list)


class ExampleClause(BaseModel):
    citation: Optional[str] = None
    category: Optional[str] = None
    text: str


class PromptBuilder(BaseModel):
    """
    Builds dynamic prompts using structured context and few-shot examples.
    """
    model_config = {
        "arbitrary_types_allowed": True
    }

    def build_clause_prompt(
        self,
        article_number: int,
        clause_number: str,
        instruction: str,
        context: StructuredContext,
        examples: List[ExampleClause]
    ) -> str:
        header = (
            f"You are an expert M&A lawyer. Draft Article {article_number}, Clause {clause_number}.\n"
            "Follow the client's LOI and structured fields strictly. Avoid placeholders.\n"
        )

        # Context block - show ALL available fields dynamically
        available_fields = {k: v for k, v in context.clean_fields.items() 
                          if not k.endswith('_source') and not k.endswith('_confidence') and v}
        
        context_block = (
            "CONTEXT:\n"
            f"- Available Fields ({len(available_fields)}): {', '.join(available_fields.keys())}\n"
            f"- Field Values: {dict(list(available_fields.items())[:5])}" + 
            ("..." if len(available_fields) > 5 else "") + "\n"
            f"- Transaction: {context.transaction_context}\n"
            f"- Legal Themes: {context.legal_themes}\n"
            f"- LOI Analysis Keys: {list(context.loi_analysis.keys())}\n"
        )

        # Examples block
        example_block_lines: List[str] = ["EXAMPLE CLAUSES (use style and structure, not parties/data):"]
        for i, ex in enumerate(examples[:5], start=1):
            cite = f" [{ex.citation}]" if ex.citation else ""
            cat = f" ({ex.category})" if ex.category else ""
            example_block_lines.append(f"-- Example {i}{cat}{cite}:\n{ex.text}\n")
        example_block = "\n".join(example_block_lines)

        # Instruction block - reference actual available fields
        key_fields_present = [k for k in available_fields.keys() if any(pattern in k.lower() 
                             for pattern in ['seller', 'buyer', 'target', 'company', 'price', 'date', 'law'])]
        
        instruction_block = (
            "INSTRUCTIONS:\n"
            f"- {instruction}\n"
            f"- Use these extracted fields in the clause: {', '.join(key_fields_present)}\n"
            "- Reference actual parties, amounts, dates, and terms from the available fields.\n"
            "- Replace ALL placeholders (●, [●], [FIELD_NAME]) with actual values.\n"
            "- Maintain consistent numbering and defined terms.\n"
            "- 300-600 words with professional legal language.\n"
        )

        return "\n\n".join([header, context_block, example_block, instruction_block])


