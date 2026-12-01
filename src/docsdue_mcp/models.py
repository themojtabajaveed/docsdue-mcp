"""Typed output schemas for the four tools.

Every model forbids extra keys, so a result can only carry what is declared here: an unexpected key (for example a manifest label)
makes the tool fail instead of reaching the client. "synthetic" and "not_tax_advice" are typed Literal[True], so the published JSON
schema pins both marks. The nested shapes were surveyed from all 40 jobs in all 5 stages."""
from typing import Literal

from pydantic import BaseModel, ConfigDict

FieldName = Literal["document_date", "total", "counterparty", "addressed_to", "period_start", "period_end"]
StageName = Literal["reviewed_labelled", "reviewed_noisy", "before_review_noisy", "auto_labelled", "auto_noisy"]
ItemState = Literal["complete", "missing", "unclear", "not_applicable", "waived"]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Marked(Strict):
    synthetic: Literal[True]
    not_tax_advice: Literal[True]


# list_demo_jobs
class JobSummary(Strict):
    job_id: str
    client: str
    period_start: str
    period_end: str
    documents_on_file: int


class DocumentRef(Strict):
    document_id: str


class DemoList(Marked):
    template: Literal["vat_quarterly"]
    jobs: list[JobSummary]
    documents: list[DocumentRef]
    note: str


# read_document
class DocumentText(Marked):
    document_id: str
    pages: int
    untrusted: Literal[True]
    how_to_read: str
    framed_text: str


# check_quote
class ParsedValue(Strict):
    date: str | None = None
    amount: str | None = None
    currency: str | None = None
    text: str | None = None
    alternatives: list[str] | None = None


class QuoteCheck(Marked):
    document_id: str
    field: FieldName
    status: Literal["verified", "needs_review"]
    quote_found_on_page: bool
    flags: list[str]
    flag_meanings: dict[str, str]
    parsed: ParsedValue
    checked_by: str


# get_checklist
class DateRange(Strict):
    start: str
    end: str


class Evidence(Strict):
    document: str
    filename: str
    by: str
    actor: str
    reason: str
    coverage: DateRange | None = None


class ItemFlag(Strict):
    code: str
    document: str
    filename: str


class ItemQuestion(Strict):
    fact: str
    question: str


class Item(Strict):
    key: str
    label: str
    state: ItemState
    severity: Literal["blocker", "warning"]
    reasons: list[str]
    explanation: str
    evidence: list[Evidence]
    request: str | None = None
    gaps: list[DateRange] | None = None
    flags: list[ItemFlag] | None = None
    question: ItemQuestion | None = None


class Question(Strict):
    fact: str
    question: str
    type: str
    options: list[str] | None = None


class Notice(Strict):
    code: str
    item: str


class Summary(Strict):
    complete: int
    missing: int
    unclear: int
    not_applicable: int
    waived: int


class Source(Strict):
    title: str
    url: str | None


class TemplateInfo(Strict):
    key: str
    title: str
    practitioner_reviewed: bool
    notice: str
    sources: list[Source]


class Checklist(Marked):
    job_id: str
    client: str
    period: str
    stage: StageName
    stage_meaning: str
    summary: Summary
    items: list[Item]
    questions: list[Question]
    notices: list[Notice]
    limits: str
    template: TemplateInfo
    decided_by: str
