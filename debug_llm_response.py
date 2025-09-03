import asyncio
import json
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '.')))

from services.openai_client import OpenAIClient

async def test_llm_response():
    """Test the LLM response directly to debug the extraction issue."""
    
    # Sample text from the first document
    sample_text = """DUE DILIGENCE REPORT
(SUMMARY)

1. Parties & Authority

LOI Section: Parties and Transaction Overview; Conditions Precedent
(Board/Shareholder Approvals)

Due Diligence Focus:

Review board resolution authorizing the transaction and confirming
CEO's power.

Confirm articles of association support share sale without third-party
consents.

Obtain and verify the Share Register Extract to ensure Seller owns 100%
of the Company's equity.

2. Transaction Structure & Carve-Outs

LOI Section: Transaction Structure and Scope (Sections 2.1–2.3);
Conditions Precedent (Carve-Out Completion)

Due Diligence Focus:

Obtain and review the Separation and Carve-Out Agreement.

Confirm legal and operational completion of carve-out transactions
(e.g., transfer of Zephyr IP Licensing BV and the legacy US business).

Verify actual asset, IP, and contract allocations through supporting
schedules.

Identify any unresolved employee, contractual, or liability cross-
allocations."""

    # Enhanced metadata prompt
    enhanced_prompt = f"""
**SYSTEM PROMPT:**

You are a senior M&A paralegal and contract data analyst, reporting to a Harvard-trained head of legal innovation at a top law firm. Your task is to extract structured metadata from complex LOI documents to power advanced cross-document correlation and due diligence review.

**INSTRUCTIONS:**

Given the full text of a LOI document for an M&A transaction:

1. **Segment the document into Logical Clauses/Sections**
    - For each numbered (or unnumbered) main clause, create a row with:
        - Section number
        - Heading/Topic
        - Main purpose or summary (1-2 sentences)
        - Any significant subtopics, if present (comma-separated)
    - Present this as a clean, multi-column table.
2. **Extract Key Entities & Attributes**
    - For each major party, term, address, and referenced element, list:
        - Entity/Attribute (e.g. Buyer, Seller Address, Price, Knowledge Group, Carve-Out Entities, Closing Date, etc.)
        - The full value/extracted data as it appears
        - The section of the document where it is stated (e.g., "2.2 (Carve-Outs)")
    - Use fields like: Buyer, Seller, Target Company, Purchase Price, Closing Date, Earnout, Escrow, Working Capital Adjustment, Net Debt, Cash, Indebtedness, Transaction Expenses, Material Adverse Effect, Knowledge Group, Carve-Out Entities, Carve-Out Plan, Disclosure Letter, Data Room, Due Diligence, Regulatory Approvals, Governing Law, Jurisdiction, Dispute Resolution, Confidentiality, Non-Compete, Non-Solicit, Representations and Warranties, Covenants, Conditions Precedent, Termination Rights, Break-Up Fees, Reverse Break-Up Fees, Specific Performance, Indemnification, Survival Period, Basket, Deductible, Cap, Escrow Period, Post-Closing Adjustments, Tax Matters, Employee Matters, Intellectual Property, Real Property, Environmental, Insurance, Litigation, Compliance, Anti-Corruption, Data Privacy, Cybersecurity, Force Majeure, Assignment, Amendment, Waiver, Severability, Entire Agreement, Counterparts, Notices, Expenses, Public Announcements, Third Party Beneficiaries
    - Present as a three-column table.
3. **List Metadata of Defined Terms and Cross-References**
    - Identify every major defined term (with quotes or capitalization, e.g. "Carve-Out Plan", "Material Adverse Effect", "Disclosure Letter", etc.), flagging:
        - The term (as used)
        - The section where it's first introduced
        - If it is cross-referenced to another document (SPA, Data Room folder, Schedule, Annex, Plan, etc.), provide the destination (e.g., "Carve-Out Plan: Annexed to SPA, see Board Resolution", "Disclosure Letter: Cites Data Room folders 4/6/9")
    - Present as a list or table.

**RULES:**

- Maintain the original document's structure and terminology. Do not summarize the business or legal content—focus on extracting structure and references.
- Surface all structured data useful for agent-driven cross-document correlation, audit, or navigation.
- Follow the output exemplar formats above exactly—ready for ingestion into a relational or vector database.
- If a data point is missing, note as "NOT FOUND" but keep its row

**DOCUMENT TEXT:**
{sample_text}

Return your analysis in the following JSON structure:
{{
    "clause_structure": [
        {{
            "section_number": "1.1",
            "heading": "Transaction Overview",
            "purpose": "Defines the basic transaction structure and parties",
            "subtopics": "Parties, Transaction Type, Consideration"
        }}
    ],
    "key_entities": [
        {{
            "entity": "Buyer",
            "value": "ABC Corporation",
            "section": "1.1 (Parties)"
        }}
    ],
    "defined_terms": [
        {{
            "term": "Material Adverse Effect",
            "first_section": "1.2 (Definitions)",
            "cross_references": "Referenced in SPA Section 4.3"
        }}
    ]
}}
"""

    # Initialize OpenAI client
    client = OpenAIClient()
    
    if not client.is_available():
        print("❌ OpenAI client not available")
        return
    
    try:
        print("🔍 Testing LLM response...")
        print("📝 Prompt length:", len(enhanced_prompt))
        
        response = client.client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[{"role": "user", "content": enhanced_prompt}],
            max_tokens=2000,
            temperature=0.1
        )
        
        analysis_text = response.choices[0].message.content.strip()
        
        print("📄 Raw LLM Response:")
        print("=" * 50)
        print(analysis_text)
        print("=" * 50)
        
        # Try to parse JSON
        json_start = analysis_text.find('{')
        json_end = analysis_text.rfind('}') + 1
        
        if json_start >= 0 and json_end > json_start:
            json_text = analysis_text[json_start:json_end]
            print("\n🔍 Extracted JSON:")
            print("=" * 50)
            print(json_text)
            print("=" * 50)
            
            try:
                parsed_json = json.loads(json_text)
                print("\n✅ Successfully parsed JSON:")
                print(json.dumps(parsed_json, indent=2))
                
                # Check what was extracted
                clauses = parsed_json.get('clause_structure', [])
                entities = parsed_json.get('key_entities', [])
                terms = parsed_json.get('defined_terms', [])
                
                print(f"\n📊 Extraction Summary:")
                print(f"   📋 Clauses: {len(clauses)}")
                print(f"   🏢 Entities: {len(entities)}")
                print(f"   📖 Defined Terms: {len(terms)}")
                
                if clauses:
                    print(f"\n📋 Sample Clauses:")
                    for i, clause in enumerate(clauses[:3]):
                        print(f"   {i+1}. {clause}")
                
                if entities:
                    print(f"\n🏢 Sample Entities:")
                    for i, entity in enumerate(entities[:3]):
                        print(f"   {i+1}. {entity}")
                
                if terms:
                    print(f"\n📖 Sample Terms:")
                    for i, term in enumerate(terms[:3]):
                        print(f"   {i+1}. {term}")
                        
            except json.JSONDecodeError as e:
                print(f"\n❌ Failed to parse JSON: {e}")
                print("Raw JSON text:", json_text)
        else:
            print("\n❌ No JSON found in response")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_llm_response()) 