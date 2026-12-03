from pydantic import BaseModel, Field


class DocumentIngestRequest(BaseModel):

    document_name: str = Field(
        min_length=3,
        max_length=200
    )

    document_text: str = Field(
        min_length=20,
        max_length=200000
    )


class DocumentIngestResponse(BaseModel):

    status: str

    document_id: str

    document_name: str

    total_chunks: int

    message: str


class RAGQuestionRequest(BaseModel):

    question: str = Field(
        min_length=5,
        max_length=2000
    )

    top_k: int = Field(
        default=3,
        ge=1,
        le=5
    )


class RAGSource(BaseModel):

    document_name: str

    document_id: str

    chunk_index: int

    distance: float


class RAGAnswerResponse(BaseModel):

    answer: str

    model: str

    sources: list[RAGSource]

    documents_retrieved: int