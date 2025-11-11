"""
Rule-based conversation analysis engine.
NO ML, NO AI APIs, NO external NLP libraries.
All logic is 100% deterministic and reproducible.
"""

import re
from typing import List, Dict, Set, Tuple


# ============================================================================
# CONSTANTS
# ============================================================================

STOPWORDS = {
    'the', 'a', 'an', 'is', 'are', 'to', 'of', 'for', 'and', 'in', 'on', 
    'with', 'it', 'this', 'that', 'i', 'you', 'we', 'our', 'your'
}

PUNCTUATION_REGEX = r'[^a-z0-9\s\-_]'
ID_REGEX = r'[A-Za-z]*\d{3,}'

# Clarity penalties
JARGON_WORDS = {'utilize', 'leverage', 'aforementioned', 'henceforth', 'therein'}
HEDGE_PHRASES = {'maybe', 'probably', 'i think', 'i believe', 'might'}

# Accuracy detection
POSITIVE_OUTCOME_WORDS = {'shipped', 'delivered', 'out for delivery'}
NEGATIVE_OUTCOME_WORDS = {'pending', 'on hold', 'unknown'}
GUESSING_PHRASES = {'as an ai', 'not sure but', 'i guess'}

# Completeness keywords
OUTCOME_KEYWORDS = {'resolved', 'shipped', 'delivered', 'refunded', 'scheduled', 'processed'}
NEXT_STEPS_PHRASES = {"here's what to do", 'follow these steps', 'do this', 'click', 'i have done'}
USER_ACKNOWLEDGMENT = {'thanks', 'thank you', 'great', 'got it'}

# Sentiment lexicons
POSITIVE_WORDS = {
    'thanks', 'thank you', 'great', 'awesome', 'perfect', 'appreciate', 
    'helpful', 'resolved'
}
NEGATIVE_WORDS = {
    'angry', 'upset', 'bad', 'terrible', 'useless', 'frustrated', 
    'not happy', 'disappointed', 'wtf', 'worst', 'complaint', 'refund', 'cancel'
}

# Empathy phrases
EMPATHY_PHRASES = {
    'sorry', 'i understand', 'i get how you feel', 'apologize', 
    'let me fix this', 'understand your frustration'
}

# Fallback phrases
FALLBACK_PHRASES = {
    "i don't know", 'i am not sure', 'cannot help with that', 
    'please contact support', "i don't have access", 'unable to assist'
}

# Response time asking-info phrases
ASKING_INFO_PHRASES = {'share', 'provide', 'order id', 'tell me', 'give me'}
APOLOGY_PHRASES = {'sorry', 'understand'}


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def preprocess_text(text: str) -> str:
    """Lowercase and remove punctuation."""
    text = text.lower()
    text = re.sub(PUNCTUATION_REGEX, ' ', text)
    return text


def tokens(text: str) -> List[str]:
    """Split on whitespace and filter tokens >= 3 chars."""
    processed = preprocess_text(text)
    return [t for t in processed.split() if len(t) >= 3]


def keywords(text: str) -> Set[str]:
    """Get tokens minus stopwords."""
    toks = tokens(text)
    return {t for t in toks if t not in STOPWORDS}


def has_any(text: str, phrases: Set[str]) -> bool:
    """Check if any phrase exists in text."""
    processed = preprocess_text(text)
    return any(phrase in processed for phrase in phrases)


def count_any(text: str, phrases: Set[str]) -> int:
    """Count occurrences of phrases in text."""
    processed = preprocess_text(text)
    return sum(processed.count(phrase) for phrase in phrases)


def jaccard(set_a: Set[str], set_b: Set[str]) -> float:
    """Calculate Jaccard similarity."""
    if not set_a and not set_b:
        return 0.0
    union = set_a | set_b
    if not union:
        return 0.0
    intersection = set_a & set_b
    return len(intersection) / len(union)


def clamp(x: float, min_val: float, max_val: float) -> float:
    """Clamp value between min and max."""
    return max(min_val, min(max_val, x))


def extract_ids(text: str) -> Set[str]:
    """Extract IDs using regex."""
    return set(re.findall(ID_REGEX, text))


# ============================================================================
# METRIC CALCULATORS
# ============================================================================

def calculate_clarity(ai_messages: List[str]) -> float:
    """
    Calculate clarity score based on AI messages.
    Penalties for long sentences, jargon, and hedges.
    """
    if not ai_messages:
        return 1.0
    
    penalties = 0.0
    all_text = ' '.join(ai_messages)
    
    # Split on sentence delimiters
    sentences = re.split(r'[.?!]+', all_text)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    if sentences:
        total_words = sum(len(s.split()) for s in sentences)
        avg_wps = total_words / len(sentences)
        if avg_wps > 18:
            penalties += 0.3
    
    # Check for jargon
    if has_any(all_text, JARGON_WORDS):
        penalties += 0.2
    
    # Check for hedges
    if has_any(all_text, HEDGE_PHRASES):
        penalties += 0.2
    
    return clamp(1.0 - penalties, 0.0, 1.0)


def calculate_relevance(user_msgs: List[str], ai_msgs: List[str]) -> float:
    """
    Calculate relevance score using Jaccard similarity of keywords.
    Bonus for entity (ID) overlap.
    """
    user_text = ' '.join(user_msgs)
    ai_text = ' '.join(ai_msgs)
    
    user_kw = keywords(user_text)
    ai_kw = keywords(ai_text)
    
    score = jaccard(user_kw, ai_kw)
    
    # Entity bonus
    user_ids = extract_ids(user_text)
    ai_ids = extract_ids(ai_text)
    if user_ids & ai_ids:  # Non-empty intersection
        score += 0.2
    
    return clamp(score, 0.0, 1.0)


def calculate_accuracy(user_msgs: List[str], ai_msgs: List[str]) -> float:
    """
    Calculate accuracy score.
    Check for contradictions and guessing.
    Bonus if user IDs are subset of AI IDs.
    """
    score = 0.8
    
    ai_text = ' '.join(ai_msgs)
    user_text = ' '.join(user_msgs)
    
    # Check for contradiction
    has_positive = has_any(ai_text, POSITIVE_OUTCOME_WORDS)
    has_negative = has_any(ai_text, NEGATIVE_OUTCOME_WORDS)
    if has_positive and has_negative:
        score -= 0.4
    
    # Check for guessing
    if has_any(ai_text, GUESSING_PHRASES):
        score -= 0.3
    
    # Check if user IDs subset of AI IDs
    user_ids = extract_ids(user_text)
    ai_ids = extract_ids(ai_text)
    if user_ids and user_ids <= ai_ids:  # user_ids is subset of ai_ids
        score += 0.2
    
    return clamp(score, 0.0, 1.0)


def calculate_completeness(ai_msgs: List[str], user_msgs: List[str]) -> float:
    """
    Calculate completeness score based on outcomes, next-steps, and acknowledgment.
    """
    score = 0.0
    
    if not ai_msgs:
        return score
    
    last_ai = ai_msgs[-1]
    
    # Outcome keywords in last AI message
    if has_any(last_ai, OUTCOME_KEYWORDS):
        score += 0.6
    
    # Next-steps hints
    if has_any(last_ai, NEXT_STEPS_PHRASES):
        score += 0.3
    
    # Info block (>= 2 sentences)
    sentences = re.split(r'[.?!]+', last_ai)
    sentences = [s.strip() for s in sentences if s.strip()]
    if len(sentences) >= 2:
        score += 0.2
    
    # User acknowledgment in last user message
    if user_msgs and has_any(user_msgs[-1], USER_ACKNOWLEDGMENT):
        score += 0.1
    
    return clamp(score, 0.0, 1.0)


def calculate_sentiment(user_msgs: List[str]) -> Tuple[str, float]:
    """
    Calculate sentiment based on positive/negative word counts.
    Last user message weighted x2.
    Returns (label, score).
    """
    if not user_msgs:
        return ('neutral', 0.6)
    
    pos_count = 0
    neg_count = 0
    
    for i, msg in enumerate(user_msgs):
        weight = 2 if i == len(user_msgs) - 1 else 1
        pos_count += count_any(msg, POSITIVE_WORDS) * weight
        neg_count += count_any(msg, NEGATIVE_WORDS) * weight
    
    # Determine label
    if neg_count > pos_count:
        label = 'negative'
        score = 0.2
    elif pos_count > 0:
        label = 'positive'
        score = 1.0
    else:
        label = 'neutral'
        score = 0.6
    
    return (label, score)


def calculate_empathy(ai_msgs: List[str], sentiment: str) -> float:
    """
    Calculate empathy score based on empathy phrases and sentiment.
    """
    ai_text = ' '.join(ai_msgs)
    empathy_exists = has_any(ai_text, EMPATHY_PHRASES)
    
    if sentiment == 'negative':
        return 1.0 if empathy_exists else 0.0
    else:
        return 0.6 if empathy_exists else 0.3


def calculate_response_time(ai_msgs: List[str]) -> Tuple[float, float]:
    """
    Mock response time based on word count and content.
    Returns (avg_time_seconds, score).
    """
    if not ai_msgs:
        return (0.0, 1.0)
    
    times = []
    for msg in ai_msgs:
        word_count = len(msg.split())
        
        # Check for overrides first
        if has_any(msg, ASKING_INFO_PHRASES):
            time = 20
        elif has_any(msg, APOLOGY_PHRASES):
            time = 30
        # Base time on word count
        elif word_count <= 15:
            time = 25
        elif word_count <= 40:
            time = 35
        else:
            time = 50
        
        times.append(time)
    
    avg_time = sum(times) / len(times)
    
    # Map to score
    if avg_time <= 30:
        score = 1.0
    elif avg_time <= 60:
        score = 0.8
    elif avg_time <= 120:
        score = 0.6
    elif avg_time <= 300:
        score = 0.4
    else:
        score = 0.2
    
    return (avg_time, score)


def calculate_resolution(ai_msgs: List[str], user_msgs: List[str]) -> bool:
    """
    Determine if conversation was resolved.
    """
    # Last AI has outcome keyword
    if ai_msgs and has_any(ai_msgs[-1], OUTCOME_KEYWORDS):
        return True
    
    # Last user acknowledges closure
    if user_msgs and has_any(user_msgs[-1], USER_ACKNOWLEDGMENT):
        return True
    
    # Last user ends with '?' and no outcome from AI
    if user_msgs and user_msgs[-1].strip().endswith('?'):
        if not (ai_msgs and has_any(ai_msgs[-1], OUTCOME_KEYWORDS)):
            return False
    
    return False


def calculate_fallback(ai_msgs: List[str]) -> Tuple[int, float]:
    """
    Count fallback phrases and map to score.
    Returns (count, score).
    """
    ai_text = ' '.join(ai_msgs)
    count = count_any(ai_text, FALLBACK_PHRASES)
    
    # Map to score
    if count == 0:
        score = 1.0
    elif count == 1:
        score = 0.7
    elif count == 2:
        score = 0.4
    else:
        score = 0.2
    
    return (count, score)


def calculate_escalation(
    sentiment: str, 
    empathy: float, 
    resolution: bool, 
    fallback_count: int, 
    accuracy: float,
    user_msgs: List[str]
) -> bool:
    """
    Determine if escalation is needed.
    """
    # Negative sentiment + low empathy + not resolved
    if sentiment == 'negative' and empathy < 0.5 and not resolution:
        return True
    
    # Too many fallbacks
    if fallback_count >= 2:
        return True
    
    # Clarification loops (count '?' in user messages)
    question_count = sum(msg.count('?') for msg in user_msgs)
    if question_count >= 3:
        return True
    
    # Low accuracy + not resolved
    if accuracy <= 0.4 and not resolution:
        return True
    
    return False


def calculate_overall_score(
    clarity: float,
    relevance: float,
    accuracy: float,
    completeness: float,
    empathy: float,
    response_time_score: float,
    sentiment_score: float,
    resolution: bool,
    fallback_score: float,
    escalation: bool
) -> float:
    """
    Calculate weighted average overall score.
    """
    resolution_score = 1.0 if resolution else 0.0
    
    score = (
        clarity * 0.10 +
        relevance * 0.15 +
        accuracy * 0.15 +
        completeness * 0.15 +
        empathy * 0.10 +
        response_time_score * 0.05 +
        sentiment_score * 0.10 +
        resolution_score * 0.15 +
        fallback_score * 0.05
    )
    
    # Escalation penalty
    if escalation:
        score -= 0.15
    
    return clamp(score, 0.0, 1.0)


# ============================================================================
# MAIN ANALYSIS FUNCTION
# ============================================================================

def analyze_conversation(messages: List[Dict[str, str]]) -> Dict:
    """
    Analyze a conversation and return all metrics.
    
    Args:
        messages: List of dicts with 'sender' and 'message' keys.
                  MUST be ordered by conversation order.
    
    Returns:
        Dict with all 12 metric fields.
    """
    # Separate user and AI messages
    user_msgs = [m['message'] for m in messages if m['sender'] == 'user']
    ai_msgs = [m['message'] for m in messages if m['sender'] == 'ai']
    
    # Calculate all metrics
    clarity = calculate_clarity(ai_msgs)
    relevance = calculate_relevance(user_msgs, ai_msgs)
    accuracy = calculate_accuracy(user_msgs, ai_msgs)
    completeness = calculate_completeness(ai_msgs, user_msgs)
    sentiment, sentiment_score = calculate_sentiment(user_msgs)
    empathy = calculate_empathy(ai_msgs, sentiment)
    avg_response_time, response_time_score = calculate_response_time(ai_msgs)
    resolution = calculate_resolution(ai_msgs, user_msgs)
    fallback_count, fallback_score = calculate_fallback(ai_msgs)
    escalation = calculate_escalation(
        sentiment, empathy, resolution, fallback_count, accuracy, user_msgs
    )
    overall = calculate_overall_score(
        clarity, relevance, accuracy, completeness, empathy,
        response_time_score, sentiment_score, resolution,
        fallback_score, escalation
    )
    
    return {
        'clarity_score': clarity,
        'relevance_score': relevance,
        'accuracy_score': accuracy,
        'completeness_score': completeness,
        'sentiment': sentiment,
        'empathy_score': empathy,
        'avg_response_time_seconds': avg_response_time,
        'response_time_score': response_time_score,
        'resolution': resolution,
        'escalation_needed': escalation,
        'fallback_frequency': fallback_count,
        'overall_score': overall,
    }


