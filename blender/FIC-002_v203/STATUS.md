# FIC-002_v203 status

**2026-12-28 18:25 UTC: READY FOR DIRECTOR REVIEW** (not sent to the client).

- Client rule (Dec 28): no end card, logo card or title. The v202 end card is removed. One small CC-BY line sits over the last 2 s of the final shot
  (the receipt push-in). Ending re-composited only (`scripts/assemble_preview.sh`, `scripts/credit_line.py`); `endcard.py` deleted.
- Checked: the ending frames before, inside and at the end of the credit window, plus a credit crop (`checks/v203_ending.jpg`, `checks/v203_credit_crop.png`).
  The film is otherwise the watched v202 picture. Duration 46.37 s (VO 44.67 s). Audio peak −6.0 dB; 4 kHz high-pass mean −43.3 dB.
  2K 72.6 MB.
- Package: the v202 packed .blend, unchanged (same sha256), renamed to v203.

## Flags against the Dec 28 MASTER_CHECKLIST (not changed: the brief said "ending only"; director's call)
- MAIN's hair greys after the orbit-wipe (the "20 years later" father) — the checklist now says MAIN's hair must read near-black.
- The final shot is the receipt (no character), camera moving — the checklist says "end on a character". The script's last line is the receipt.
- "DA KRAS FILMS" is printed on in-world props (menu cover, receipt header). It is not a title card, but flagging it under the new logo rule.
- The receipt carries the plan's lime highlight ring (a planned device, not a stray outline).
