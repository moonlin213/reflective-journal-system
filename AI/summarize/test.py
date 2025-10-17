# test.py
from text_summarizer import TextSummarizer

# 1) Direct text
txt = (
    "HPI: 61-year-old male professor with progressive loss of vision OS since yesterday; "
    "curtain now involving central vision. Flashes and floaters OS 7 days ago. "
    "S/p cataract surgery OS 3 weeks ago. Exam: VA OS CF @ 3 ft; IOP OS 11; "
    "Shafer’s sign OS; DFE OS: mac-off RD with horseshoe tear at 2 o’clock."
)
s = TextSummarizer(device="auto")
out = s.summarize_text(txt)
print("TL;DR:\n", out["tldr"])
print("\nSummary:\n", out["summary"])

# 2) From file
out2 = s.summarize_file("sample_entry.txt")
print("\n[FILE] TL;DR:\n", out2["tldr"])
print("\n[FILE] Summary:\n", out2["summary"])
