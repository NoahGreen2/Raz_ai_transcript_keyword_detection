"""
AI Keyword Dictionary for Conference Call Transcript Analysis

Sources:
1. Research Proposal (Section 5.3): Core AI terminology for identifying AI-related
   disclosures in earnings conference calls.
2. Gajšt (2025) "AI-Related Terminology in English as a Reflection of AI Application
   in Business" - 50 AI-related adjectival compounds (AI-+ed-participle) categorized
   by level of AI involvement.

Categories from Gajšt (2025):
  A. Full control of AI (autonomous creator) - AI is the primary agent
  B. Strong involvement of AI (significant contributor to human-led processes)
  C. Supportive role of AI (supplementary tool in human-led processes)
  D. AI as a framework (general reference / broad association with AI)
"""

# =============================================================================
# CORE AI TERMS (from Research Proposal Section 5.3)
# These are the primary terms used to identify AI-related text in transcripts
# =============================================================================
CORE_AI_TERMS = [
    "artificial intelligence",
    "machine learning",
    "deep learning",
    "GPT",
    "ChatGPT",
    "automation",
    "algorithmic",
    "algorithm",
    "forecasting model",
    "neural network",
    "natural language processing",
    "NLP",
    "computer vision",
    "robotic process automation",
    "RPA",
    "generative AI",
    "gen AI",
    "large language model",
    "LLM",
    "predictive analytics",
    "predictive model",
    "intelligent automation",
    "cognitive computing",
    "chatbot",
    "virtual assistant",
    "AI model",
    "AI system",
    "AI tool",
    "AI platform",
    "AI solution",
    "AI technology",
    "AI capability",
    "AI initiative",
    "AI strategy",
    "AI investment",
    "AI adoption",
    "AI implementation",
    "AI integration",
    "AI application",
    "AI infrastructure",
    "AI governance",
    "AI ethics",
    "AI risk",
    "AI regulation",
    "AI compliance",
    "AI transparency",
    "AI accountability",
    "responsible AI",
    "explainable AI",
    "AI bias",
]

# =============================================================================
# AI-RELATED ADJECTIVAL COMPOUNDS (from Gajšt 2025)
# Structured as "AI-+ed-participle" functioning as premodifiers in noun phrases
# =============================================================================

# Category A: Full control of AI - AI as autonomous creator
# AI is the primary agent; autonomous action with minimal human intervention
CATEGORY_A_FULL_CONTROL = [
    "AI-controlled",
    "AI-crafted",
    "AI-created",
    "AI-designed",
    "AI-dominated",
    "AI-driven",
    "AI-generated",
    "AI-led",
    "AI-made",
    "AI-managed",
    "AI-narrated",
    "AI-operated",
    "AI-produced",
    "AI-run",
]

# Category B: Strong involvement of AI - significant contributor to human-led processes
# AI works together with humans substantially; enhances and amplifies human activities
CATEGORY_B_STRONG_INVOLVEMENT = [
    "AI-accelerated",
    "AI-altered",
    "AI-augmented",
    "AI-backed",
    "AI-boosted",
    "AI-empowered",
    "AI-enhanced",
    "AI-equipped",
    "AI-fuelled",
    "AI-fueled",  # American spelling variant
    "AI-guided",
    "AI-infused",
    "AI-integrated",
    "AI-manipulated",
    "AI-optimized",
    "AI-powered",
    "AI-upgraded",
]

# Category C: Supportive role of AI - supplementary tool in human-led processes
# AI aids human activities but humans maintain primary control
CATEGORY_C_SUPPORTIVE = [
    "AI-assisted",
    "AI-aided",
    "AI-supported",
    "AI-facilitated",
    "AI-informed",
    "AI-suggested",
    "AI-recommended",
    "AI-influenced",
    "AI-predicted",
]

# Category D: AI as a framework - general reference / broad association
# Conceptual association with AI; not expressing active role in processes
CATEGORY_D_FRAMEWORK = [
    "AI-based",
    "AI-derived",
    "AI-focused",
    "AI-induced",
    "AI-inspired",
    "AI-oriented",
    "AI-related",
    "AI-trained",
]

# Additional lower-frequency compounds from the corpus (Figure 2 in Gajšt 2025)
ADDITIONAL_COMPOUNDS = [
    "AI-curated",
    "AI-centric",
    "AI-selected",
    "AI-capable",
]

# =============================================================================
# EXPANDED TECHNOLOGY TERMS
# Additional terms commonly found in corporate AI disclosures during earnings calls
# =============================================================================
EXPANDED_TECH_TERMS = [
    "machine intelligence",
    "automated decision",
    "data science",
    "data-driven",
    "AI-first",
    "digital transformation",
    "smart automation",
    "intelligent system",
    "autonomous system",
    "recommendation engine",
    "sentiment analysis",
    "image recognition",
    "speech recognition",
    "text mining",
    "data mining",
    "reinforcement learning",
    "supervised learning",
    "unsupervised learning",
    "transfer learning",
    "foundation model",
    "transformer model",
    "convolutional neural network",
    "recurrent neural network",
    "generative adversarial",
    "Copilot",
    "OpenAI",
    "Claude",
    "Gemini",
    "Anthropic",
]

# =============================================================================
# COMPILE ALL KEYWORDS
# =============================================================================
ALL_ADJECTIVAL_COMPOUNDS = (
    CATEGORY_A_FULL_CONTROL
    + CATEGORY_B_STRONG_INVOLVEMENT
    + CATEGORY_C_SUPPORTIVE
    + CATEGORY_D_FRAMEWORK
    + ADDITIONAL_COMPOUNDS
)

ALL_KEYWORDS = (
    CORE_AI_TERMS
    + ALL_ADJECTIVAL_COMPOUNDS
    + EXPANDED_TECH_TERMS
)

# Mapping from compound to category for classification
COMPOUND_CATEGORY_MAP = {}
for term in CATEGORY_A_FULL_CONTROL:
    COMPOUND_CATEGORY_MAP[term.lower()] = "A_full_control"
for term in CATEGORY_B_STRONG_INVOLVEMENT:
    COMPOUND_CATEGORY_MAP[term.lower()] = "B_strong_involvement"
for term in CATEGORY_C_SUPPORTIVE:
    COMPOUND_CATEGORY_MAP[term.lower()] = "C_supportive"
for term in CATEGORY_D_FRAMEWORK:
    COMPOUND_CATEGORY_MAP[term.lower()] = "D_framework"
for term in ADDITIONAL_COMPOUNDS:
    COMPOUND_CATEGORY_MAP[term.lower()] = "additional"


def get_all_keywords():
    """Return a deduplicated list of all AI keywords (lowercased)."""
    seen = set()
    result = []
    for kw in ALL_KEYWORDS:
        lower = kw.lower()
        if lower not in seen:
            seen.add(lower)
            result.append(lower)
    return result


def get_keyword_category(keyword):
    """Return the category of an AI keyword.

    Returns one of:
        'core_ai_term', 'A_full_control', 'B_strong_involvement',
        'C_supportive', 'D_framework', 'additional', 'expanded_tech'
    """
    lower = keyword.lower()
    if lower in COMPOUND_CATEGORY_MAP:
        return COMPOUND_CATEGORY_MAP[lower]
    if lower in [t.lower() for t in CORE_AI_TERMS]:
        return "core_ai_term"
    if lower in [t.lower() for t in EXPANDED_TECH_TERMS]:
        return "expanded_tech"
    return "unknown"
