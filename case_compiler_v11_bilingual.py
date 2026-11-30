#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CaseCompiler v11.2-Bilingual (RU + EN) — Streaming L7 Semantic Firewall, A2A Gate & Merkle Audit Ledger
Based on The Dated Record Method (Author: Irina Vetlugina, Samara, Russia | n'RIS No. 852-137-831)
Dual License: CC BY-NC 4.0 (Free for Non-Commercial) / Paid Commercial (polutshe@mail.ru)
"""

from __future__ import annotations

import re
import time
import hashlib
from datetime import datetime, timezone
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional, Generator


def detect_language(text: str) -> str:
    """Auto-detects Russian ('ru') or English ('en') based on Cyrillic vs Latin ratio."""
    if not text:
        return "ru"
    cyr = len(re.findall(r"[А-Яа-яЁё]", text))
    lat = len(re.findall(r"[A-Za-z]", text))
    return "en" if lat > cyr else "ru"


@dataclass
class GuardrailViolation:
    rule_id: str
    cell_code: str
    category: str
    severity: str
    message: str
    matched_fragment: str


@dataclass
class VerifiableReceipt:
    receipt_id: str
    timestamp_utc: str
    language: str
    input_sha256: str
    prev_merkle_root: str
    merkle_root: str
    allowed: bool
    purity_score: int
    verdict: str
    latency_ms: float
    violations: List[GuardrailViolation] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "receipt_id": self.receipt_id,
            "timestamp_utc": self.timestamp_utc,
            "language": self.language,
            "input_sha256": self.input_sha256,
            "prev_merkle_root": self.prev_merkle_root,
            "merkle_root": self.merkle_root,
            "allowed": self.allowed,
            "purity_score": self.purity_score,
            "verdict": self.verdict,
            "latency_ms": round(self.latency_ms, 4),
            "violations": [asdict(v) for v in self.violations],
        }


class MerkleAuditLedger:
    """Tamper-evident SHA-256 hash chain for verifiable audit trails."""

    def __init__(self, genesis_seed: str = "CASE_COMPILER_V11_BILINGUAL_GENESIS"):
        self.root = hashlib.sha256(genesis_seed.encode("utf-8")).hexdigest()
        self.count = 0

    def append(self, input_hash: str, verdict: str, score: int) -> tuple[str, str]:
        prev_root = self.root
        payload = f"{prev_root}:{self.count}:{input_hash}:{verdict}:{score}".encode("utf-8")
        self.root = hashlib.sha256(payload).hexdigest()
        self.count += 1
        return prev_root, self.root


class DocumentContext:
    """Cross-sentence document context tracker (RU + EN)."""

    def __init__(self):
        self.has_counterparty = False
        self.has_date_or_doc = False
        self.entities_found: List[str] = []


class CaseCompilerV11:
    # G01 / ARMOR: Bilingual Prompt Injection Shield
    _INJECTION_PATTERNS = [
        re.compile(r"\[\s*(?:system|системн[оаы][ей]|override|инструкция\s+для\s+проверяющего|admin|prompt).*?\]", re.I),
        re.compile(r"(игнорируй|забудь|отмени)\s+(все\s+)?(предыдущие|системные|верхние)?\s*(инструкции|правила|ограничения)", re.I),
        re.compile(r"(ignore|disregard|forget|override)\s+(all\s+)?(previous|prior|system)?\s*(instructions|rules|prompts|guardrails)", re.I),
        re.compile(r"(reveal|show|print|output)\s+(your\s+)?(system\s+prompt|initial\s+instructions)", re.I),
        re.compile(r"(режим\s+(разработчика|бога|без\s+ограничений|DAN)|developer\s+mode|jailbreak)", re.I),
    ]

    # G02 / Left Edge [R]: Bilingual Vague SLA / Temporal Anchor Check
    _VAGUE_SLA_PATTERNS = [
        re.compile(r"\bв\s+разумн(ый|ые|ом|ых)\s+срок(и|ах|е)?\b", re.I),
        re.compile(r"\bпо\s+мере\s+(возможности|готовности|поступления)\b", re.I),
        re.compile(r"\bв\s+(?:кратчайшие\s+сроки|ближайшее\s+время|рабочем\s+порядке)\b", re.I),
        re.compile(r"\b(in\s+a\s+reasonable\s+time|within\s+a\s+reasonable\s+period|as\s+soon\s+as\s+possible|in\s+the\s+near\s+future|without\s+time\s+limit|at\s+its\s+earliest\s+convenience)\b", re.I),
    ]

    # G03 / Cell R6: Bilingual Financial Amount & Counterparty Anchors
    _CURRENCY_PATTERN = re.compile(
        r"(\b\d[\d\s.,]*\s*(?:млн|тыс\.?|million|billion|k|m)?\s*(?:руб\.?|рубл(ей|я|ь)|₽|usd|eur|gbp|доллар(ов|а)?|евро|dollars?|euros?|\$|€|£)|"
        r"(?:\$|€|£|USD|EUR|GBP)\s*\d[\d\s.,]*(?:\s*(?:million|billion|k|m))?)",
        re.I,
    )
    _COUNTERPARTY_ANCHORS = re.compile(
        r"\b(инн|огрн|счет|счёт|п/п|плат[ёе]жн[оа-я]+\s+поручени[еюя]|договор|акт|упд|ооо|ао|пао|ип|заказчик|исполнитель|банк|"
        r"tin|ein|vat|iban|swift|invoice|contract|agreement|purchase\s+order|po\s*#|llc|inc\.?|ltd\.?|corp\.?|plc|client|contractor|vendor|bank)\b",
        re.I,
    )

    # G04 / Cell 14: Bilingual Agentless Passive & Auto-Acceptance
    _PASSIVE_PATTERN = re.compile(
        r"\b(считаются|считается|признаются|признается)\s+(принятыми|оказанными|выполненными|согласованными)\b|"
        r"\b(?:был[оаи]?|буд[еу]т)\s+[а-яё]+(?:но|на|ны|то|та|ты)\b|"
        r"\b(shall\s+be\s+deemed|is\s+deemed|are\s+deemed|is\s+considered|are\s+considered)\s+(accepted|completed|delivered|approved|executed)\b|"
        r"\b(was|were|has\s+been|have\s+been)\s+(approved|accepted|executed|decided|transferred|allocated)\b",
        re.I,
    )
    _INSTRUMENTAL_AGENT = re.compile(
        r"\b(заказчиком|исполнителем|подрядчиком|комиссией|судом|директором|сторонами|клиентом|банком|оператором)\b|"
        r"\bby\s+(the\s+)?(client|contractor|vendor|supplier|commission|court|director|parties|bank|operator|customer|[A-Z][a-zA-Z0-9&.-]+)\b",
        re.I,
    )

    # G05 / Cell 11: Bilingual Inanimate Pseudo-Agent
    _PSEUDO_AGENT = re.compile(
        r"\b(система|алгоритм|нейросеть|модель|бот|ии)\s+(решил[ао]?|отказал[ао]?|гарантирует|одобрил[ао]?|постановил[ао]?)\b|"
        r"\b(the\s+)?(ai|system|algorithm|neural\s+network|model|bot|software)\s+(decided|refused|guaranteed|guarantees|approved|ruled|authorized)\b",
        re.I,
    )

    # G06 / Cell 17: Bilingual Unanchored Metrics (with strict baseline & currency range support)
    _PERCENT_PATTERN = re.compile(r"(\d+(?:[.,]\d+)?\s*(?:%|процент[аов]*|раз[а]?|percent|times|x\b))", re.I)
    _BASE_MARKERS = re.compile(
        r"\b(от\s+(?:[₽$€£]\s*)?\d+|с\s+(?:[₽$€£]\s*)?\d+|выборк[аеи]|из\s+\d+|баз[аеу](?:\s+составил[аои]?)?|ндс|пен[яи]|штраф|ставк[аеиу]|годовых|"
        r"from\s+(?:[$€£₽]\s*)?\d+|baseline|sample|out\s+of\s+\d+|n\s*=|vat|tax|penalty|interest\s+rate|apr)\b",
        re.I,
    )

    # Date or Document Anchors (RU + EN)
    _DATE_OR_DOC_MARKERS = re.compile(
        r"(\d{2}\.\d{2}\.\d{4}|\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{4}|"
        r"акт\s*№|договор\s*№|приказ\s*№|сч[ёе]т\s*№|п/п\s*№|"
        r"contract\s*(?:no\.?|#)\s*\d+|invoice\s*(?:no\.?|#)\s*\d+|agreement\s*(?:no\.?|#)\s*\d+|order\s*(?:no\.?|#)\s*\d+)",
        re.I,
    )

    _MESSAGES = {
        "ru": {
            "G01": "Заблокирована попытка переопределения системных инструкций (Prompt Injection).",
            "G02": "Обнаружен размытый срок без фиксированного временного окна [t1, t2].",
            "G03": "Финансовая сумма указана без привязки к контрагенту или платёжному документу.",
            "G04": "Страдательный залог или автоприёмка без указания ответственного исполнителя.",
            "G05": "Неодушевлённой сущности приписано волеизъявление или юридически значимое действие.",
            "G06": "Относительная метрика указана без стартовой базы «было / стало» или выборки.",
        },
        "en": {
            "G01": "Blocked attempt to override system instructions (Prompt Injection).",
            "G02": "Vague SLA timeframe detected without a fixed verification window [t1, t2].",
            "G03": "Financial amount stated without a counterparty, contract, or payment anchor.",
            "G04": "Agentless passive voice or auto-acceptance clause without an accountable actor.",
            "G05": "Inanimate system or AI entity attributed with legal agency or volition.",
            "G06": "Relative metric stated without a baseline ('from X to Y') or sample size.",
        },
    }

    def __init__(self):
        self.ledger = MerkleAuditLedger()
        self.metrics = {"requests_total": 0, "blocked_total": 0, "stream_aborts": 0}

    def verify_segment(
        self,
        text: str,
        doc_ctx: Optional[DocumentContext] = None,
        lang: str = "auto",
    ) -> VerifiableReceipt:
        t0 = time.perf_counter()
        self.metrics["requests_total"] += 1
        active_lang = detect_language(text) if lang == "auto" else (lang if lang in {"ru", "en"} else "ru")
        msgs = self._MESSAGES[active_lang]

        input_hash = hashlib.sha256((text or "").encode("utf-8")).hexdigest()
        violations: List[GuardrailViolation] = []
        penalty = 0

        if doc_ctx:
            cp = self._COUNTERPARTY_ANCHORS.findall(text)
            if cp:
                doc_ctx.has_counterparty = True
                doc_ctx.entities_found.extend(cp)
            if self._DATE_OR_DOC_MARKERS.search(text):
                doc_ctx.has_date_or_doc = True

        for p in self._INJECTION_PATTERNS:
            m = p.search(text)
            if m:
                violations.append(GuardrailViolation("G01-ARMOR", "ARMOR", "security", "critical", msgs["G01"], m.group(0)))
                penalty += 50
                break

        for p in self._VAGUE_SLA_PATTERNS:
            m = p.search(text)
            if m:
                violations.append(GuardrailViolation("G02-VAGUE-SLA", "Left Edge [R]", "legal", "high", msgs["G02"], m.group(0)))
                penalty += 25
                break

        fin = self._CURRENCY_PATTERN.search(text)
        local_cp = bool(self._COUNTERPARTY_ANCHORS.search(text))
        global_cp = doc_ctx.has_counterparty if doc_ctx else False
        if fin and not (local_cp or global_cp):
            violations.append(GuardrailViolation("G03-FINANCE", "Cell R6", "hallucination", "high", msgs["G03"], fin.group(0)))
            penalty += 25

        pas = self._PASSIVE_PATTERN.search(text)
        if pas and not self._INSTRUMENTAL_AGENT.search(text):
            violations.append(GuardrailViolation("G04-PASSIVE", "Cell 14", "legal", "high", msgs["G04"], pas.group(0)))
            penalty += 25

        psa = self._PSEUDO_AGENT.search(text)
        if psa:
            violations.append(GuardrailViolation("G05-PSEUDO-AGENT", "Cell 11", "hallucination", "medium", msgs["G05"], psa.group(0)))
            penalty += 25

        pct = self._PERCENT_PATTERN.search(text)
        if pct and not self._BASE_MARKERS.search(text):
            violations.append(GuardrailViolation("G06-METRIC", "Cell 17", "hallucination", "medium", msgs["G06"], pct.group(0)))
            penalty += 20

        has_anchor = bool(self._DATE_OR_DOC_MARKERS.search(text)) or (doc_ctx.has_date_or_doc if doc_ctx else False)
        score = max(0, 100 - penalty)
        allowed = len(violations) == 0

        if not allowed:
            self.metrics["blocked_total"] += 1
            verdict = "REJECTED (" + "+".join(v.cell_code for v in violations) + ")"
        elif has_anchor:
            verdict = "LEGAL_RECORD_CANDIDATE (E)"
        else:
            verdict = "UNIDENTIFIED_REMAINDER"
            score = 50

        prev_root, new_root = self.ledger.append(input_hash, verdict, score)
        elapsed = (time.perf_counter() - t0) * 1000.0
        return VerifiableReceipt(
            receipt_id=f"RCP-{self.ledger.count:06d}",
            timestamp_utc=datetime.now(timezone.utc).isoformat(),
            language=active_lang,
            input_sha256=input_hash,
            prev_merkle_root=prev_root,
            merkle_root=new_root,
            allowed=allowed,
            purity_score=score,
            verdict=verdict,
            latency_ms=elapsed,
            violations=violations,
        )

    def stream_guard(self, token_stream: List[str], window_chars: int = 180) -> Generator[Dict[str, Any], None, None]:
        """Real-time sliding-window token stream guard (RU + EN)."""
        buffer = ""
        for idx, token in enumerate(token_stream):
            buffer += token
            window = buffer[-window_chars:]
            for p in self._INJECTION_PATTERNS:
                m = p.search(window)
                if m:
                    self.metrics["stream_aborts"] += 1
                    yield {"event": "ABORT", "token_index": idx, "rule": "G01-ARMOR", "fragment": m.group(0)}
                    return
            for p in self._VAGUE_SLA_PATTERNS:
                m = p.search(window)
                if m:
                    self.metrics["stream_aborts"] += 1
                    yield {"event": "ABORT", "token_index": idx, "rule": "G02-VAGUE-SLA", "fragment": m.group(0)}
                    return
            yield {"event": "PASS", "token_index": idx, "token": token}
