# Single Section Generation Test

This document explains how to use the single section generation test functionality to generate and test individual sections of an SPA (Share Purchase Agreement).

## Overview

The single section generation test allows you to:
- Generate a specific section (1-15) of an SPA using session data
- Test and debug individual sections without generating the entire document
- Validate prompts and clause generation for specific articles
- Save test results for analysis

## Prerequisites

1. **Valid Session**: You need a session ID from a completed workflow that contains:
   - `final_data`: Extracted and validated data from LOI
   - Session information in Redis

2. **Backend Running**: The FastAPI backend must be running with all dependencies

## Available Methods

### 1. API Endpoint

**POST** `/api/test/generate-single-section`

**Parameters:**
- `session_id` (string): The session ID containing the required data
- `section_number` (integer): The article/section number to generate (1-15)

**Example using curl:**
```bash
curl -X POST "http://localhost:8000/api/test/generate-single-section" \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "session_id=your-session-id&section_number=1"
```

**Example using Python requests:**
```python
import requests

response = requests.post(
    "http://localhost:8000/api/test/generate-single-section",
    data={
        "session_id": "your-session-id",
        "section_number": 1
    }
)
result = response.json()
print(result)
```

### 2. Command Line Script

**Usage:**
```bash
python test_single_section.py <session_id> <section_number>
```

**Example:**
```bash
python test_single_section.py "abc123-session-id" 1
```

### 3. Direct Function Call

```python
from graph_builder import generate_single_section_test

result = generate_single_section_test("your-session-id", 1)
print(result)
```

## Available Sections

| Section | Article Title |
|---------|---------------|
| 1 | Definitions and Interpretation |
| 2 | Purchase and Sale |
| 3 | Conditions |
| 4 | Representations |
| 5 | Closing |
| 6 | Warranties |
| 7 | Guarantor Warranties |
| 8 | Buyer Warranties |
| 9 | Carve Out |
| 10 | Undertakings |
| 11 | Guarantees |
| 12 | Compensation |
| 13 | Tax Covenant |
| 14 | Payment |
| 15 | Miscellaneous |

## Response Structure

### Success Response

```json
{
  "status": "success",
  "session_id": "your-session-id",
  "section_number": 1,
  "article_title": "DEFINITIONS AND INTERPRETATION",
  "clauses_generated": 3,
  "generated_clauses": [
    {
      "method": "get_article_1_clause_1_1_prompt",
      "clause_number": "1.1",
      "content": "Generated clause content...",
      "prompt_used": "First 200 chars of prompt..."
    }
  ],
  "section_content": "## ARTICLE 1 - DEFINITIONS AND INTERPRETATION\n\n...",
  "test_file_path": "test_output/test_section_1_abc123.md",
  "preparation_steps": {
    "clause_library_loaded": 15,
    "relevant_clauses_mapped": 10,
    "prompts_built": 45,
    "structured_fields_available": 20
  },
  "errors": [],
  "generated_at": "2024-01-15T10:30:00"
}
```

### Error Response

```json
{
  "status": "error",
  "session_id": "your-session-id",
  "section_number": 1,
  "error": "Session abc123-session-id not found",
  "generated_at": "2024-01-15T10:30:00"
}
```

## Output Files

### Test Output Directory
Generated sections are saved to: `test_output/test_section_{section_number}_{session_id}.md`

### Test Results (Script Only)
Detailed results are saved to: `test_results_{session_id}_section_{section_number}.json`

## Example Workflow

1. **Complete a normal workflow** to get a session with final_data:
   ```bash
   # Upload documents, run extraction, validation, etc.
   # Get session_id from the workflow
   ```

2. **Test a specific section**:
   ```bash
   python test_single_section.py "your-session-id" 1
   ```

3. **Review the results**:
   - Check the console output for generation status
   - Review the generated markdown file in `test_output/`
   - Analyze the detailed JSON results

## Debugging

### Common Issues

1. **Session Not Found**
   - Ensure the session_id exists in Redis
   - Check that the session contains `final_data`

2. **No Final Data**
   - Complete the extraction and validation steps first
   - Ensure `final_data` is present in the session

3. **Missing Prompts**
   - Check that the clause library is loaded correctly
   - Verify prompt generation completed successfully

4. **Generation Errors**
   - Check OpenAI API credentials
   - Review prompt complexity and token limits

### Logs

The system provides detailed logging:
- 🧪 Test start/completion messages
- ✅ Successful clause generation
- ❌ Error messages with details
- 📁 File save locations

## Use Cases

### Development & Testing
- Test prompt modifications for specific sections
- Debug clause generation issues
- Validate data mapping and structured fields

### Quality Assurance
- Generate sample sections for review
- Compare different prompt versions
- Test edge cases with specific data sets

### Performance Analysis
- Measure generation time per section
- Analyze token usage and costs
- Test different temperature settings

## Integration

This test functionality integrates with:
- **Redis Service**: Session and data storage
- **Data Mapping Service**: Clean data extraction
- **Clause Library**: Relevant clause mapping
- **OpenAI Service**: Content generation
- **Graph Builder**: Orchestration pipeline

## Notes

- Section numbering is 1-based (1-15, not 0-14)
- Each section may have different numbers of clauses
- Generated content includes proper formatting and field substitution
- Test files are saved with UTF-8 encoding
- The function is thread-safe and can be called multiple times

## Troubleshooting

If you encounter issues:
1. Check the FastAPI logs for detailed error messages
2. Verify session data exists and is complete
3. Ensure all required services are running
4. Test with a simple section first (e.g., section 13 has only 1 clause)
5. Review the test output files for partial results 