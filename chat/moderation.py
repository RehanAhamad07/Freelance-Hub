import re

PHONE_PATTERNS = [
    re.compile(r'(\+?\d{1,4}[\s.-]?)?\(?\d{2,4}\)?[\s.-]?\d{3,4}[\s.-]?\d{3,4}'),
    re.compile(r'\b\d{10,13}\b'),
]

EMAIL_PATTERN = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')

SOCIAL_PATTERNS = [
    re.compile(r'(?:whatsapp|whats\s*app|wa\.me|telegram|t\.me|discord|skype|signal)\s*[:\-]?\s*[\w@#.+/]+', re.IGNORECASE),
    re.compile(r'(?:instagram|insta|ig|snapchat|snap|twitter|facebook|fb)\s*[:\-@]?\s*[\w.]+', re.IGNORECASE),
]

PAYMENT_PATTERNS = [
    re.compile(r'(?:paypal|venmo|cash\s*app|zelle|crypto|bitcoin|btc|ethereum|eth|usdt)\s*[:\-]?\s*[\w@.]+', re.IGNORECASE),
    re.compile(r'(?:send\s+(?:money|payment|funds)\s+(?:to|via|through))', re.IGNORECASE),
    re.compile(r'\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b'),
    re.compile(r'\b0x[a-fA-F0-9]{40}\b'),
]

SUSPICIOUS_URL_PATTERNS = [
    re.compile(r'(?:bit\.ly|tinyurl|goo\.gl|t\.co|short\.link|rb\.gy)/[\w]+', re.IGNORECASE),
]

ABUSIVE_PATTERNS = [
    re.compile(r'\bf+u+c+k+', re.IGNORECASE),
    re.compile(r'\bs+h+i+t+', re.IGNORECASE),
    re.compile(r'\ba+s+s+h+o+l+e+', re.IGNORECASE),
    re.compile(r'\bb+i+t+c+h+', re.IGNORECASE),
    re.compile(r'\bid+i+o+t+', re.IGNORECASE),
    re.compile(r'\bst+u+p+i+d+', re.IGNORECASE),
]


def moderate_message(text):
    if not text or not isinstance(text, str):
        return {'flagged': False, 'reasons': [], 'severity': 'low'}

    reasons = []
    severity = 'low'

    # Check phone
    for pat in PHONE_PATTERNS:
        if pat.search(text):
            reasons.append('Contains phone number — sharing contact info off-platform is not allowed')
            severity = 'medium'
            break

    # Check email
    if EMAIL_PATTERN.search(text):
        reasons.append('Contains email address — keep communications on-platform')
        severity = 'medium'

    # Check social
    for pat in SOCIAL_PATTERNS:
        if pat.search(text):
            reasons.append('Contains social media / messaging handle — off-platform contact detected')
            severity = 'medium'
            break

    # Check payment
    for pat in PAYMENT_PATTERNS:
        if pat.search(text):
            reasons.append('Off-platform payment attempt detected — all transactions must go through FreelanceHub')
            severity = 'high'
            break

    # Check suspicious url
    for pat in SUSPICIOUS_URL_PATTERNS:
        if pat.search(text):
            reasons.append('External link detected — be cautious with links from unknown sources')
            break

    # Check abusive language
    for pat in ABUSIVE_PATTERNS:
        if pat.search(text):
            reasons.append('Message contains inappropriate language')
            severity = 'high' if severity == 'high' else 'medium'
            break

    return {
        'flagged': len(reasons) > 0,
        'reasons': reasons,
        'severity': severity
    }
