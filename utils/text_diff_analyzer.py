import difflib
import re

def analyze_text_changes(original, humanized):
    """
    Analyze the changes between original and humanized text.
    Returns a list of change descriptions with examples.
    """
    changes = []
    
    # Check for contractions expanded
    contractions = {
        "can't": "cannot", "won't": "will not", "don't": "do not",
        "doesn't": "does not", "isn't": "is not", "aren't": "are not",
        "wasn't": "was not", "weren't": "were not", "hasn't": "has not",
        "haven't": "have not", "hadn't": "had not", "wouldn't": "would not",
        "shouldn't": "should not", "couldn't": "could not"
    }
    
    for contr, expanded in contractions.items():
        if contr in original.lower() and expanded in humanized.lower():
            changes.append({
                "type": "Contraction Expansion",
                "from": contr,
                "to": expanded,
                "reason": "Formal tone - Expands contractions for academic/professional writing",
                "icon": "📝"
            })
    
    # Check for added transitions
    transitions = [
        "Moreover,", "Additionally,", "Furthermore,", "Hence,",
        "Therefore,", "Consequently,", "Nonetheless,", "Nevertheless,",
        "In contrast,", "On the other hand,", "In addition,", "As a result,"
    ]
    
    for trans in transitions:
        if trans in humanized and trans not in original:
            changes.append({
                "type": "Transition Added",
                "from": "(beginning of sentence)",
                "to": trans,
                "reason": "Flow - Adds academic transitions for better coherence",
                "icon": "➡️"
            })
    
    # Analyze word count difference
    orig_words = len(original.split())
    new_words = len(humanized.split())
    if new_words > orig_words:
        changes.append({
            "type": "Word Enhancement",
            "from": f"{orig_words} words",
            "to": f"{new_words} words",
            "reason": f"Enrichment - Added {new_words - orig_words} words for natural expression",
            "icon": "📈"
        })
    
    # Check for synonym replacements using simple diff
    orig_words_list = original.lower().split()
    new_words_list = humanized.lower().split()
    
    # Find word differences (simple approach)
    matcher = difflib.SequenceMatcher(None, orig_words_list, new_words_list)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == 'replace' and (i2 - i1) == (j2 - j1) == 1:
            # Single word replacement - likely a synonym
            old_word = orig_words_list[i1]
            new_word = new_words_list[j1]
            if old_word != new_word and len(old_word) > 3:
                changes.append({
                    "type": "Synonym Replacement",
                    "from": old_word,
                    "to": new_word,
                    "reason": "Variety - Replaces words with synonyms to avoid repetition",
                    "icon": "🔄"
                })
    
    return changes

def generate_visual_diff(original, humanized):
    """
    Generate a visual word-by-word diff highlighting changes.
    Returns HTML-like markdown with highlighted differences.
    """
    orig_words = original.split()
    new_words = humanized.split()
    
    matcher = difflib.SequenceMatcher(None, orig_words, new_words)
    
    diff_original = []
    diff_humanized = []
    
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == 'equal':
            # Words that stayed the same
            diff_original.extend(orig_words[i1:i2])
            diff_humanized.extend(new_words[j1:j2])
        elif tag == 'delete':
            # Words removed
            for word in orig_words[i1:i2]:
                diff_original.append(f"~~{word}~~")
        elif tag == 'insert':
            # Words added
            for word in new_words[j1:j2]:
                diff_humanized.append(f"**{word}**")
        elif tag == 'replace':
            # Words changed
            for word in orig_words[i1:i2]:
                diff_original.append(f"~~{word}~~")
            for word in new_words[j1:j2]:
                diff_humanized.append(f"**{word}**")
    
    return {
        "original_diff": " ".join(diff_original),
        "humanized_diff": " ".join(diff_humanized)
    }