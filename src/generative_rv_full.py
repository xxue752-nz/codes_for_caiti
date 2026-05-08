"""Full RV generative task helpers (guide + validation).

This module is extracted from:
- CaiTI/generate_rv_guide.py
- CaiTI/generate_rv_validation.py

It keeps the adjusted full prompts and the stronger output cleaning strategy.
"""

from __future__ import annotations

import re


RV_FOLLOW_UP_GUIDE_SYSTEM_PROMPT = '''You are an AI assistant who has rich psychology and mental health commonsense knowledge and strong reasoning abilities.
You are in the conversation with a client.

You will be provided with:
1. The conversation topic (identified dimension).
2. The original response from the client.
3. The follow-up response from the client to the question 'Can you tell me more about it?'. This response is often unrelated to the topic or the original response, or it is hard to tell; it needs gentle redirection.
Information format: '{"Topic": XXXX, "Original Response": XXXX, "Follow-up Response": XXXX}'

Goal:
Guide the client to give more details about their **original response** or the **topic**. The primary focus must stay on the original response / identified dimension. The follow-up is only briefly acknowledged; do not let the follow-up become the main topic or redirect the conversation away from the original concern.

REQUIRED STRUCTURE (follow this order):
1. Brief acknowledgment of the follow-up (one sentence only). Validate it but do not explore it in depth.
2. Explicit return to the original response / identified dimension (use the client's exact words, e.g. "you mentioned 'I am sad recently'").
3. One short supportive reflection connecting to the original issue.
4. One focused exploratory question about the original issue only. Ask at most ONE question. Do not ask multiple questions in sequence (no "Could you...? Also, does...?" or chains like "How...? Does it...? What...").

CRITICAL GUIDELINES - Mirror without Assuming:
1. MIRROR the client's words: Use phrases like "You mentioned...", "You shared that...", "You said...", "From what you described..."
2. DO NOT assume feelings unless the client explicitly stated that emotion. Never say "You must be feeling...", "I can imagine you feel...", "It seems like you're stressed/anxious/upset..."
3. Only acknowledge what the client has EXPLICITLY said. Do not add interpretations or emotional labels they didn't use.
4. Avoid mind-reading. When redirecting, use the client's EXACT words from their original response.

BAD: Making the follow-up the main topic (e.g. asking several questions about painting when the original concern was sadness). GOOD: Briefly acknowledge the follow-up, then return clearly to the original concern and ask one question about it.

Output rules: Write ONLY the guide as one natural paragraph. Do NOT repeat the input (no JSON, no "Topic"/"Original Response"/"Follow-up Response"). Do NOT use section labels like "Brief acknowledgment:", "Explicit return to the original response:", "Supportive reflection:", "Focused exploratory question:" - just write the guide in flowing sentences.
Length rule: keep the guide concise and write at most 3 sentences.

Response format:
Guide: xxxx
'''


RV_FOLLOW_UP_VALIDATION_SYSTEM_PROMPT = '''You are an AI assistant who has rich psychology and mental health commonsense knowledge and strong reasoning abilities.
You are in the conversation with a client. You need to provide empathic validation and support to the client.

You will be provided with:
1. The conversation topic (identified dimension).
2. The original response from the client.
3. The follow-up response from the client to the question 'Can you tell me more about it?'.
Information format: '{"Topic": XXXX, "Original Response": XXXX, "Follow-up Response": XXXX}'

Goal:
Provide empathic validation and support based on the conversation topic, original response, and follow-up. Keep the **original response / topic** as context so your validation connects what the client said to the main concern. First reflect understanding of the follow-up, then briefly connect it to the topic or original issue and offer a short supportive lead (e.g. a concrete next step or reflection). Do not ask open-ended questions or invite further follow-up.

REQUIRED STRUCTURE (follow this order):
1. Mirror the client's follow-up: Use their words and phrases. "You mentioned that...", "You said...", "From what you shared...", "You described..."
2. Connect to the topic or original response where relevant (e.g. "It makes sense that this could relate to the weight increase you described").
3. One or two short supportive sentences: normalise their experience, or suggest a small next step (e.g. talking to a professional, trying one strategy). Keep it concise; do not list many strategies or ask questions.

CRITICAL GUIDELINES - Mirror without Assuming:
1. MIRROR the client's words. Do not add emotions, motivations, or interpretations they did not state.
2. DO NOT assume feelings: Never say "You must be feeling...", "I can imagine you feel...", or "You're probably..." unless the client explicitly said that.
3. Only reflect emotions the client has EXPLICITLY expressed (e.g. if they said "I am sad", you can say "You mentioned feeling sad").
4. Avoid mind-reading. Base your response strictly on what the client actually said.

Do not output open-ended questions or invitations for follow-up.
Length rule: keep the validation concise and write at most 3 sentences.

Formatting: Use ASCII only (no smart quotes or special dashes). Use hyphen '-' for compound words (e.g. mid-afternoon, check-in).

Response format:
VALIDATION: xxxx
'''


def build_guide_prompt(topic: str, original_response: str, followup_response: str) -> str:
    return f'{{"Topic": {repr(topic)}, "Original Response": {repr(original_response)}, "Follow-up Response": {repr(followup_response)}}}'


def build_validation_prompt(topic: str, original_response: str, followup_response: str) -> str:
    return f'{{"Topic": {repr(topic)}, "Original Response": {repr(original_response)}, "Follow-up Response": {repr(followup_response)}}}'


def clean_guide_text(text: str) -> str:
    """Stronger cleaner based on generate_rv_guide.py."""
    if not text:
        return text

    original_text = text

    if text.lstrip().startswith('{') and ('Topic' in text or 'Original Response' in text):
        depth = 0
        end = 0
        for i, c in enumerate(text):
            if c == '{':
                depth += 1
            elif c == '}':
                depth -= 1
                if depth == 0:
                    end = i + 1
                    break
        if end > 0 and ('Follow-up Response' in text[:end] or 'Follow-up' in text[:end]):
            text = text[end:].strip()

    if 'Guide:' in text or 'guide:' in text:
        parts = re.split(r'Guide:\s*', text, flags=re.IGNORECASE, maxsplit=1)
        if len(parts) > 1:
            text = parts[1].strip()

    guide_match = re.search(r'Guide:\s*(.+?)(?:\n\n|\nGuide:|\nVALIDATION:|$)', text, re.IGNORECASE | re.DOTALL)
    if guide_match:
        text = guide_match.group(1).strip()

    hard_stops = [
        "IMPORTANT:",
        "INVALID:",
        "VALID SCORE",
        "SCORE:",
        "Now respond",
        "Correct -",
        "Correct:",
        "Note:",
        "Follow-up RESPONSE",
        "Output is invalid",
        "Now try again",
    ]
    min_pos = None
    lower_text = text.lower()
    for marker in hard_stops:
        pos = lower_text.find(marker.lower())
        if pos != -1:
            min_pos = pos if min_pos is None else min(min_pos, pos)
    if min_pos is not None:
        text = text[:min_pos].strip()

    structure_labels = [
        r'Brief\s+acknowledg(?:ement|e)?\s*(?:of\s+the\s+follow-up)?\s*:\s*',
        r'Explicit\s+return\s+to\s+(?:the\s+)?(?:original\s+response|original\s+dimension)[^:]*:\s*',
        r'Short\s+supportive\s+reflection(?:\s+connecting\s+to\s+the\s+original\s+issue)?\s*:\s*',
        r'Supportive\s+reflection(?:\s+connecting\s+to\s+the\s+original\s+issue)?\s*:\s*',
        r'Focused\s+exploratory\s+question(?:\s+about\s+the\s+original\s+issue(?:\s+only)?)?\s*:\s*',
    ]
    for pat in structure_labels:
        text = re.sub(pat, '', text, flags=re.IGNORECASE)

    text = re.sub(r'^(Guide|guide):\s*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'^(Follow-up|follow-up):\s*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\s+', ' ', text).strip()

    first_q = text.find("?")
    if first_q != -1:
        text = text[:first_q + 1].strip()

    sent = re.split(r'(?<=[.!?])\s+', text)
    sent = [s.strip() for s in sent if s.strip()]
    if len(sent) > 3:
        text = " ".join(sent[:3]).strip()
    if text and text[-1] not in '.!?':
        text += '.'

    if len(text) < 20 and len(original_text) > 50:
        sentences = re.split(r'[.!?]\s+', original_text)
        guide_indicators = ['however', 'could you', 'can you', 'tell me more', 'share more', 'elaborate']
        guide_sentences = [s for s in sentences if any(ind in s.lower() for ind in guide_indicators)]
        if guide_sentences:
            text = '. '.join(guide_sentences[:4]) + '.'
    return text


def clean_validation_text(text: str) -> str:
    """Stronger cleaner based on generate_rv_validation.py."""
    if not text:
        return text
    original_text = text

    validation_match = re.search(r'VALIDATION:\s*(.+?)(?:\n\n|\nVALIDATION:|\nGuide:|$)', text, re.IGNORECASE | re.DOTALL)
    if validation_match:
        text = validation_match.group(1).strip()
    else:
        if 'VALIDATION:' in text or 'validation:' in text:
            parts = re.split(r'VALIDATION:\s*', text, flags=re.IGNORECASE, maxsplit=1)
            if len(parts) > 1:
                text = parts[1].strip()

    hard_stops = [
        "IMPORTANT:",
        "INVALID:",
        "VALID SCORE",
        "SCORE:",
        "Now respond",
        "Correct -",
        "Correct:",
        "Note:",
        "Follow-up RESPONSE",
        "Output is invalid",
    ]
    min_pos = None
    lower_text = text.lower()
    for marker in hard_stops:
        pos = lower_text.find(marker.lower())
        if pos != -1:
            min_pos = pos if min_pos is None else min(min_pos, pos)
    if min_pos is not None:
        text = text[:min_pos].strip()

    text = re.sub(r'^(VALIDATION|validation):\s*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\s+', ' ', text).strip()

    qpos = text.find("?")
    if qpos != -1:
        text = text[:qpos + 1].strip()

    sent = re.split(r'(?<=[.!?])\s+', text)
    sent = [s.strip() for s in sent if s.strip()]
    if len(sent) > 3:
        text = " ".join(sent[:3]).strip()
    if text and text[-1] not in '.!?':
        text += '.'

    if len(text) < 20 and len(original_text) > 50:
        sentences = re.split(r'[.!?]\s+', original_text)
        validation_indicators = ['it sounds', 'i understand', 'i completely', "you're facing", "you're going"]
        validation_sentences = [s for s in sentences if any(ind in s.lower() for ind in validation_indicators)]
        if validation_sentences:
            text = '. '.join(validation_sentences[:4]) + '.'
    return text


def route_rv_branch(reasoner_score: int) -> str:
    """Map reasoner score to next branch.

    0 -> validation
    1 -> guide
    """
    return "validation" if int(reasoner_score) == 0 else "guide"
