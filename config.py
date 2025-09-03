import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("Warning: python-dotenv not found. Using environment variables directly.")
    pass

class Settings:
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    USE_BEDROCK: bool = os.getenv("USE_BEDROCK", "true").lower() == "true"
    BEDROCK_DEFAULT_MODEL: str = os.getenv("BEDROCK_DEFAULT_MODEL", "haiku")
    BEDROCK_QUALITY_MODEL: str = os.getenv("BEDROCK_QUALITY_MODEL", "sonnet")
    BEDROCK_COST_SAVING_MODEL: str = os.getenv("BEDROCK_COST_SAVING_MODEL", "haiku")
    AWS_ACCESS_KEY_ID: str = os.getenv("AWS_ACCESS_KEY_ID", "")
    AWS_SECRET_ACCESS_KEY: str = os.getenv("AWS_SECRET_ACCESS_KEY", "")
    AWS_DEFAULT_REGION: str = os.getenv("AWS_DEFAULT_REGION", "us-east-1")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = os.getenv("LOG_FORMAT", "%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    TESSERACT_PATH: str = os.getenv("TESSERACT_PATH", "/usr/local/bin/tesseract")
    # LLM chunking limits (characters) – make configurable
    MAX_DOC_CHARS_ANALYZER: int = int(os.getenv("MAX_DOC_CHARS_ANALYZER", "0"))  # 0 = no truncation
    MAX_DOC_CHARS_SECTIONS: int = int(os.getenv("MAX_DOC_CHARS_SECTIONS", "0"))
    MAX_DOC_CHARS_STRUCTURED: int = int(os.getenv("MAX_DOC_CHARS_STRUCTURED", "0"))
    MAX_DOC_CHARS_CAP_TABLE: int = int(os.getenv("MAX_DOC_CHARS_CAP_TABLE", "0"))
    MAX_CHUNK_CHARS_FACTS: int = int(os.getenv("MAX_CHUNK_CHARS_FACTS", "0"))
    MAX_CHUNK_CHARS_SENTENCES: int = int(os.getenv("MAX_CHUNK_CHARS_SENTENCES", "0"))
    # Toggle single-pass extraction (one LLM call per document)
    SINGLE_PASS_EXTRACTION: bool = os.getenv("SINGLE_PASS_EXTRACTION", "true").lower() == "true"
    ENABLE_SENTENCE_LABELS: bool = os.getenv("ENABLE_SENTENCE_LABELS", "false").lower() == "true"
    
    @property
    def has_aws_credentials(self) -> bool:
        """Check if AWS credentials are available"""
        return bool(self.AWS_ACCESS_KEY_ID and self.AWS_SECRET_ACCESS_KEY)
    
    @property
    def has_openai_key(self) -> bool:
        """Check if OpenAI API key is available"""
        return bool(self.OPENAI_API_KEY)

config = Settings() 