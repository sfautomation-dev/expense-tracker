"""
Expense classifier using rule-based and ML approaches.
"""
import logging
import re
from typing import Optional, Tuple
from collections import defaultdict

logger = logging.getLogger(__name__)


# Rule-based merchant-to-category mapping
MERCHANT_RULES = {
    # Transport
    r"uber|lyft|taxi|grab": "Transport",
    r"shell|bp|exxon|chevron|gas|petrol": "Transport",
    r"amtrak|bus|transit|metro|train": "Transport",
    r"parking|parkwhiz": "Transport",
    
    # Food & Dining
    r"uber eats|doordash|grubhub|delivery": "Food",
    r"cafe|coffee|starbucks|dunkin": "Food",
    r"restaurant|diner|pizzeria|burger|mcdonald|pizza": "Food",
    r"grocery|safeway|whole foods|trader joe|costco|walmart": "Food",
    r"whole.*foods|kroger|target": "Food",
    
    # Utilities
    r"electric|power|gas company|water|internet|comcast|verizon|at\&t": "Utilities",
    r"enel|utility|eletropaulo": "Utilities",
    
    # Shopping & Retail
    r"amazon|ebay|aliexpress": "Shopping",
    r"apple|microsoft|adobe": "Shopping",
    r"walmart|target|costco|best buy": "Shopping",
    r"nike|adidas|uniqlo|h&m|forever 21": "Shopping",
    r"ulta|sephora|makeup": "Shopping",
    
    # Entertainment
    r"netflix|spotify|hulu|disney|hbo|gaming": "Entertainment",
    r"movie|cinema|theater|concert|ticketmaster": "Entertainment",
    r"steam|playstation|xbox|game": "Entertainment",
    r"book|amazon.*book": "Entertainment",
    
    # Healthcare
    r"pharmacy|cvs|walgreens|doctor|hospital|clinic|medical": "Healthcare",
    r"dentist|dental|eye|vision|optical": "Healthcare",
    r"medicine|rx|prescription": "Healthcare",
    r"gym|fitness|yoga": "Healthcare",
    
    # Work & Office
    r"office|supplies|staples|office depot": "Work",
    r"adobe|microsoft|slack|github": "Work",
    r"coworking|workspace": "Work",
    
    # Other
    r"misc|other|unknown": "Other",
}


def normalize_text(text: str) -> str:
    """
    Normalize text for classification.
    - Convert to lowercase
    - Remove special characters
    """
    if not text:
        return ""
    text = text.lower().strip()
    return text


def classify_with_rules(merchant: str, description: str = "") -> Tuple[Optional[str], str, float]:
    """
    Classify a transaction using rule-based matching.

    Args:
        merchant: Merchant name
        description: Transaction description

    Returns:
        Tuple of (category, source, confidence)
        - category: Category name or None if no match
        - source: Always "rule" for rule-based classification
        - confidence: Score between 0.0 and 1.0
    """
    search_text = f"{normalize_text(merchant)} {normalize_text(description)}".strip()

    if not search_text:
        return None, "rule", 0.0

    # Check each rule against the search text
    for pattern, category in MERCHANT_RULES.items():
        if re.search(pattern, search_text):
            confidence = 0.95  # High confidence for exact rule matches
            logger.debug(f"Rule match: pattern={pattern}, text={search_text}, category={category}")
            return category, "rule", confidence

    # No match found
    return None, "rule", 0.0


def classify_with_ml(merchant: str, description: str = "") -> Tuple[Optional[str], str, float]:
    """
    Classify a transaction using ML (placeholder/stub).

    This is a stub function where a trained model would be loaded and used.
    In production, you would:
    1. Load a pre-trained model (e.g., serialized sklearn model)
    2. Vectorize merchant + description using TF-IDF
    3. Pass through the model
    4. Return predicted category and confidence

    Args:
        merchant: Merchant name
        description: Transaction description

    Returns:
        Tuple of (category, source, confidence)
        - category: Category name or None
        - source: "ml" for ML classification
        - confidence: Score between 0.0 and 1.0
    """
    # Placeholder: returns None to indicate ML model not available
    # To enable ML:
    # 1. Train a model on labeled data
    # 2. Save it (e.g., using joblib or pickle)
    # 3. Load it here: model = joblib.load("models/classifier.pkl")
    # 4. Vectorize and predict:
    #    text = normalize_text(f"{merchant} {description}")
    #    features = vectorizer.transform([text])
    #    prediction = model.predict_proba(features)
    #    ...
    
    logger.debug(f"ML classifier not yet implemented for: {merchant}")
    return None, "ml", 0.0


def classify(merchant: str, description: str = "") -> Tuple[Optional[str], str, float]:
    """
    Classify a transaction into a category.

    Tries rule-based classification first, falls back to ML if rules don't match.

    Args:
        merchant: Merchant name
        description: Transaction description (optional)

    Returns:
        Tuple of (category, source, confidence)
        - category: Category name or None if unclassifiable
        - source: "rule", "ml", or "unknown"
        - confidence: Score between 0.0 and 1.0
    """
    # Try rule-based classifier first
    category, source, confidence = classify_with_rules(merchant, description)
    if category and confidence >= 0.5:
        return category, source, confidence

    # Try ML classifier as fallback
    category, source, confidence = classify_with_ml(merchant, description)
    if category and confidence >= 0.5:
        return category, source, confidence

    # Default: unclassified
    logger.debug(f"Could not classify: {merchant}")
    return None, "unknown", 0.0
