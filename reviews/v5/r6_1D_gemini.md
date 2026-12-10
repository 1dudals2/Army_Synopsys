# r6 1D_care_spec — independent review, Gemini opinion

- Figure: proposal/v5_options/img/1D_care_spec.png (drawer's redraw onto NCO jacket 1A), sent downsized to 1200×750.
- Reference image 2: proposal/v5_options/img/1_officer_vs_nco.png (1200×750), right panel = decided 1A.
- Model: gemini-4-neon, max-tokens 6000, thinking budget 2000.
- Asked about: jacket identity vs 1A, pointer accuracy ①–⑥ (especially the ③ ring), whether the buttons are matte, layout balance, legibility at 660 px, top refinements.

## Prompt

You are an independent design reviewer for a Korean Army NCO dress-uniform proposal. Elegance and clarity matter most ("세련되고 미적인게 제일 중요해").

IMAGE 1 is the figure under review: "10년 입는 옷 사양" (care/durability spec of the NCO service jacket). IMAGE 2 is a reference figure only (right panel = the decided NCO jacket "1A": black body, dark green 암록 upper collar continuing behind the neck, thin gold collar edge, 암록 shoulder straps with gold edge, gold 상사 rank insignia, wine tie, 3S service band on both sleeves with a round gold 정근장 badge in the middle).

Front view: screen-left = wearer's right.

Numbered callouts in IMAGE 1 and what each must point at:
① 허리 옆 조절 탭 ±2.5cm — the small tab with a button and a ↔ arrow on the screen-left waist.
② 솔기 여유분 2cm — the white dashed lines along the screen-right body side seam (lower ②) and inner sleeve seam (upper ②).
③ 겉에서 끼우는 정근장 — the round gold badge in the middle of the screen-left sleeve band; it is marked with a thin white/grey ring and a vertical leader line down to the ③ marker below the cuff.
④ 무광 금색 단추 — the front buttons (all jacket buttons are meant to be matte gold).
⑤ 안쪽 손질법 라벨 — the dashed rectangle with text lines inside the chest.
⑥ 함께 지급: 보관 커버·옷걸이 — the garment cover and wide hanger in the grey panel.

Please answer briefly, point by point:
1. Does the jacket in IMAGE 1 read as the same jacket as the right panel of IMAGE 2 (colours, collar, straps, rank, tie, sleeve band)? Any visible difference other than matte buttons?
2. Pointer accuracy: for each of ①–⑥, is it unambiguous what the number points at? Is the ③ ring + leader clear and tidy, or does the ring read as part of the badge? Would you change it (concretely)?
3. Matte buttons: do all gold buttons on the jacket (front, pockets, shoulder straps, waist tab) look equally matte? Name any that look glossy/different.
4. Layout and balance on the 1200×750 canvas: margins left/right/top/bottom, alignment of list vs panel vs jacket, crowding. Give concrete px moves only if clearly better.
5. Legibility when shown ~660 px wide: anything that becomes unreadable (the 정근장 badge, ring, markers, dashed lines)?
6. Elegance: the 1–3 highest-value refinements, if any. Say "no change" where nothing is needed. Do not suggest new text labels or rank-like shapes (no chevrons, bars, diamonds, stars).

## Gemini answer (verbatim)

1. **Consistency with IMAGE 2 (1A):**
   Yes—colours, 암록 upper collar with gold edge, shoulder straps, gold 상사 rank, wine tie, and 3S sleeve bands with the 정근장 badge all match. The only minor difference (other than matte buttons and the added spec graphics) is the **bottom center hem**: IMAGE 1 has a slightly curved/cutaway front hem, whereas IMAGE 2 has a completely flat, straight hem.

2. **Pointer accuracy (①–⑥):**
   - **①, ②, ④, ⑤, ⑥:** All unambiguous and cleanly placed.
   - **③:** Slightly ambiguous—the tight, bright white ring hugs the badge so closely that it reads like a white/silver bezel on the badge itself. **Concrete change:** Either widen the ring by ~4–5 px with a thinner, softer grey/white hairline so there is clear breathing room, or drop the ring altogether and end the vertical leader line with a small dot just below the badge’s bottom edge.

3. **Matte buttons:**
   All gold buttons (front 4, chest pockets, lower pockets, shoulder straps, and waist tab) look consistently matte with no glossy outliers.

4. **Layout and balance (1200×750):**
   The vertical alignment between the ①–⑥ list and the ⑥ grey panel is very clean, and there is no crowding. However, the outer margins are asymmetric (jacket is ~30 px from the left edge vs. the grey panel ~100 px from the right edge), and the grey panel sits lower than the jacket hem.
   - **Concrete moves:** Shift the jacket **+20–25 px right** (and optionally the right column **-10 px left**) to balance the left/right margins, and trim **~15–20 px** off the bottom of the grey panel so its base aligns cleanly with the jacket hem.

5. **Legibility at ~660 px wide:**
   The typography, numbered markers, and dashed lines all remain crisp and readable. Only the **③ badge + ring** suffers: at ~55% scale, the thick white ring visually merges with the small gold 정근장 badge.

6. **Elegance (highest-value refinements):**
   1. **Lighten/open up the ③ callout:** Give the ring more breathing room with a thinner hairline (or use a simple leader line + dot) so the gold 정근장 badge reads cleanly at both full and 660 px width.
   2. **Balance the grid:** Shift the jacket ~20 px right to equalize left/right margins and align the bottom of the ⑥ panel with the jacket hem.
   3. **Match the hem (minor):** Flatten the slight center-front curve at the bottom hem to match IMAGE 2 exactly.
## Reviewer disposition (what was applied)

| Point | Verdict | Action |
|---|---|---|
| 1. Hem differs from IMAGE 2 (curved vs flat) | Not a real difference. base1 `WIN = (226, 86, 774, 750)` crops the jacket above the hem ("아랫단은 자른다"). 1D shows the whole jacket. | None |
| 2. ③ ring hugs the badge and reads as a white bezel, worse at 660 px | Real. There was a gap of under 2 px between the 5.5 px white halo and the 정근장 (r ≈ 11.7). | Ring radius changed from badge + 4.5 to badge + 9, and the white halo from 5.5 to 4.5. The grey line stays 2.2 and the leader is unchanged. The gap is now about 7 px at 1200 and 4 px at 660, so the ring reads as a callout. |
| 3. All buttons look matte | Gemini says yes, but in the SVG the waist-tab button still used `url(#gGold)`, which is now the glossy rank/정근장 gradient from `defs_3y()`. The old 1D had a matte gGold, so this was a regression. You can see the highlight in a 2× crop. | `waist_tab(..., grad=)` parameter added (default `gGold`, so other callers are unchanged). 1D passes `d1Gold`, so all 11 jacket buttons share the matte gradient. |
| 4. Margins asymmetric (L 32 / R 100). Panel bottom (724) sags below the hem (695), leaving a 26 px bottom margin | Real. The drawer's own Gemini run raised the same point. | Whole figure translated (+34, −4) and the right column moved −18. Margins are now L 66 / R 66 / T 48.5 / B 48. The right column (53.5–702) lines up with the jacket (48.5–691). Gaps inside each part are unchanged. |
| 5. 660 px legibility | Only the ③ ring was flagged, and it is fixed by the change in row 2. | — |
| 6. Elegance refinements | Covered by rows 2 and 4. | — |

Proof: all 37 FIGS from the 14 v5figs modules were regenerated in memory with the drawer's cat1.py and with the reviewed cat1.py. Only `1D_care_spec` differs. md5 of all 86 SVG/PNG files under design/v5 and proposal/v5_options/img was taken before and after the fix: only 1D_care_spec.svg and 1D_care_spec.png changed.
