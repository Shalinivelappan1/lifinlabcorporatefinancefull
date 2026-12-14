        if b2.button("🙋 Student absent: pick another", width="stretch") and ss.pick:
            others = [r for r in avail_s if r != ss.pick["roll"]]
            if others: ss.pick["roll"] = random.choice(others)
        if b3.button("❓ Same student, new question", width="stretch") and ss.pick:
            others = [q for q in avail_q if q[2] != ss.pick["q"][2]]
            if others: ss.pick["q"] = random.choice(others)
        st.caption(f"{len(avail_s)} students and {len(avail_q)} questions left in the pool.")
        if ss.pick:
            m, lv, qtext, pts, follow = ss.pick["q"]
            _roll = html.escape(str(ss.pick["roll"]))
            _nm_raw = ss.names.get(ss.pick["roll"], "") if shownames else ""
            _nm = html.escape(str(_nm_raw).strip())
            _same = [
                r for r in pool_students
                if r != ss.pick["roll"]
                and str(ss.names.get(r, "")).strip().lower() == str(_nm_raw).strip().lower()
            ] if _nm else []

            if _nm:
                st.markdown(
                    f"""
                    <div style="text-align:center;margin:18px 0 8px;padding:18px 14px;
                                background:#EEF2FA;border:2px solid #213F9A;border-radius:16px">
                        <div style="font-size:16px;font-weight:700;letter-spacing:2px;
                                    color:#5B6075;text-transform:uppercase">Student selected</div>
                        <div style="font-size:54px;font-weight:850;color:#213F9A;
                                    line-height:1.15;margin:8px 0 14px">{_nm}</div>
                        <div style="display:inline-block;background:#213F9A;color:white;
                                    padding:9px 18px;border-radius:10px;font-size:23px;
                                    font-weight:800;letter-spacing:1px">
                            Roll number: {_roll}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                if _same:
                    st.warning(
                        f"More than one student in this section has the name {_nm_raw}. "
                        f"Please identify this student by the full roll number: {_roll}."
                    )
            else:
                st.markdown(
                    f"""
                    <div style="text-align:center;margin:18px 0 8px;padding:18px 14px;
                                background:#EEF2FA;border:2px solid #213F9A;border-radius:16px">
                        <div style="font-size:16px;font-weight:700;color:#5B6075;
                                    text-transform:uppercase">Roll number</div>
                        <div style="font-size:54px;font-weight:850;color:#213F9A;
                                    letter-spacing:2px;line-height:1.2">{_roll}</div>
                        <div style="font-size:14px;color:#8A4B08;margin-top:8px">
                            Upload a roster with Section, Roll number and Name to display student names.
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            st.markdown(f"<p style='text-align:center'><span class='tag' style='background:{LEVEL_COL[lv]}'>{lv}</span><span class='tag' style='background:#5B6075'>{MODNAME[m]}</span></p>", unsafe_allow_html=True)
            st.markdown(f"<div style='text-align:center;font-size:32px;font-weight:700;color:#33384D;line-height:1.3;margin:10px 0 8px'>{qtext}</div>", unsafe_allow_html=True)
            with st.expander("✅ What a good answer includes", expanded=ss.pick.get("shown", False)):
                for p in pts: st.markdown(f"- {p}")
                st.markdown(f"**Follow-up:** {follow}")
                mm = MOD[m]; st.caption(f"Analogy you can offer: {mm['analogy']}")
            st.markdown("**How did the student do?**")
            r1, r2, r3, r4 = st.columns(4)
            def rate(score):
                ss.log.append(dict(time=datetime.datetime.now().strftime("%d %b %H:%M"), section=sec, roll=ss.pick["roll"], name=ss.names.get(ss.pick["roll"], ""), topic=MODNAME[m], type=lv, question=qtext, rating=score))
                ss.called.add(ss.pick["roll"]); ss.asked.add(qtext); ss.pick = None
            if r1.button("🌟 Excellent", width="stretch"): rate("Excellent"); st.rerun()
            if r2.button("👍 Good", width="stretch"): rate("Good"); st.rerun()
            if r3.button("🔁 Partial: needs help", width="stretch"): rate("Partial"); st.rerun()
            if r4.button("⏭️ Skip (don't log)", width="stretch"): ss.pick = None; st.rerun()
        if ss.log:
            st.caption(f"Logged this session: {len(ss.log)} answers. Download the log in Roster and log.")

    # ---------------------------------------------------------------- question bank (self-practice)
with tabs[2]:
    st.subheader("Question bank: practise explaining on your own")
    st.caption("Read the question, say or write your answer first, then reveal the model answer. Use 'One at a time' to test yourself and keep a review list.")
    c1, c2, c3 = st.columns([2.4, 1.4, 1.2])
    qbm = c1.multiselect("Topics", list(MODNAME), default=list(MODNAME), format_func=lambda k: MODNAME[k], key="qb_mods")
    qbl = c2.multiselect("Question type", ["Define", "Explain", "Apply"], default=["Explain", "Apply"], key="qb_lv")
    mode = c3.radio("Mode", ["See all", "One at a time"], key="qb_mode")
    bank = [q for q in QUESTIONS + term_questions(qbm) if q[0] in qbm and q[1] in qbl]
    ss.setdefault("qb_done", set()); ss.setdefault("qb_review", set())
    st.caption(f"{len(bank)} questions · {len([q for q in bank if q[2] in ss.qb_done])} marked 'got it' · {len([q for q in bank if q[2] in ss.qb_review])} to review")
    if mode == "See all":
        only_rev = st.toggle("Show only questions I marked 'review again'", key="qb_onlyrev")
        for m in [k for k in MODNAME if k in qbm]:
            items = [q for q in bank if q[0] == m and (not only_rev or q[2] in ss.qb_review)]
            if not items: continue
            st.markdown(f"### {MODNAME[m]}")
            for i, (mm, lv, qtext, pts, follow) in enumerate(items, 1):
                mark = " ✅" if qtext in ss.qb_done else (" 🔁" if qtext in ss.qb_review else "")
                st.markdown(f"<span class='tag' style='background:{LEVEL_COL[lv]}'>{lv}</span> **{i}. {qtext}**{mark}", unsafe_allow_html=True)
                with st.expander("Reveal the answer"):
                    for p in pts: st.markdown(f"- {p}")
                    st.markdown(f"**Think further:** {follow}")
                    k1, k2 = st.columns(2)
                    if k1.button("✅ Got it", key=f"qbg_{m}_{i}_{lv}"): ss.qb_done.add(qtext); ss.qb_review.discard(qtext); st.rerun()
                    if k2.button("🔁 Review again", key=f"qbr_{m}_{i}_{lv}"): ss.qb_review.add(qtext); ss.qb_done.discard(qtext); st.rerun()
    else:
        pool = [q for q in bank if q[2] not in ss.qb_done]
        if st.button("➡️ Next question", type="primary") or ss.get("qb_cur") is None or ss.qb_cur not in bank:
            ss.qb_cur = random.choice(pool) if pool else None; ss.qb_show = False
        if not pool and not ss.get("qb_cur"):
            st.success("You've marked every question in this selection as 'got it'. Reset below to start again.")
        elif ss.qb_cur:
            m, lv, qtext, pts, follow = ss.qb_cur
            st.markdown(f"<span class='tag' style='background:{LEVEL_COL[lv]}'>{lv}</span><span class='tag' style='background:#5B6075'>{MODNAME[m]}</span>", unsafe_allow_html=True)
            st.markdown(f"<div style='font-size:28px;font-weight:700;color:#33384D;margin:10px 0'>{qtext}</div>", unsafe_allow_html=True)
            st.text_area("Your answer (optional: write it before you reveal)", key=f"qb_txt_{hash(qtext)}", height=100)
            if st.button("👀 Reveal the answer"): ss.qb_show = True
            if ss.get("qb_show"):
                card("<b>A good answer includes</b><ul>" + "".join(f"<li>{p}</li>" for p in pts) + f"</ul><b>Think further:</b> {follow}", "grn")
                k1, k2 = st.columns(2)
                if k1.button("✅ Got it", key="qb1_got"): ss.qb_done.add(qtext); ss.qb_review.discard(qtext); ss.qb_cur = None; st.rerun()
                if k2.button("🔁 Review again", key="qb1_rev"): ss.qb_review.add(qtext); ss.qb_cur = None; st.rerun()
    if st.button("♻️ Reset my progress", key="qb_reset"):
        ss.qb_done = set(); ss.qb_review = set(); ss.qb_cur = None; st.rerun()

# ---------------------------------------------------------------- concepts
with tabs[3]:
    st.subheader("The course on one page per topic")
    pick = st.radio("Topic", list(MODNAME), format_func=lambda k: MODNAME[k], horizontal=True, key="con_mod")
    m = MOD[pick]
    card(f"<b>The idea.</b> {m['idea']}")
    for l in m["latex"]: st.latex(l)
    a, b = st.columns(2)
    with a: card(f"<b>Analogy.</b> {m['analogy']}", "grn")
    with b: card(f"<b>Common trap.</b> {m['trap']}", "red")
    card(f"<b>Where we used it.</b> {m['cases']}", "org")
    st.markdown("**Key terms in this topic**")
    st.dataframe(pd.DataFrame([(t, mean, ex) for t, mm, mean, ex in JARGON if mm == pick], columns=["Term", "Meaning", "Example"]), hide_index=True, width="stretch")
    st.markdown("**Questions you could be asked**")
    for q in [q for q in QUESTIONS if q[0] == pick]:
        with st.expander(f"{q[1]} · {q[2]}"):
            for p in q[3]: st.markdown(f"- {p}")
            st.markdown(f"**Follow-up:** {q[4]}")

# ---------------------------------------------------------------- jargon
with tabs[4]:
    st.subheader(f"Jargon buster: {len(JARGON)} terms")
    c1, c2 = st.columns([2, 1])
    qry = c1.text_input("Search a term or idea", placeholder="e.g. beta, PVGO, sunk, DPO")
    fm = c2.multiselect("Topics", list(MODNAME), format_func=lambda k: MODNAME[k], key="jg_mods")
    rows = [(t, MODNAME[m], mean, ex) for t, m, mean, ex in JARGON if (not fm or m in fm) and (not qry or qry.lower() in (t + mean + ex).lower())]
    st.dataframe(pd.DataFrame(rows, columns=["Term", "Topic", "Meaning", "Example"]), hide_index=True, width="stretch", height=560)
    with st.expander("🃏 Flashcard mode"):
        if st.button("Next card"):
            ss.fc = random.choice(JARGON)
        if "fc" in ss:
            t, m, mean, ex = ss.fc
            st.markdown(f"### {t}")
            if st.toggle("Show meaning", key="fc_show"):
                card(f"{mean}<br><i>Example: {ex}</i>", "grn")

# ---------------------------------------------------------------- practice
with tabs[5]:
    st.subheader("Practice problems: step by step")
    st.caption("Type your answer for each step and check it. Stuck? Open the hint, then the worked step.")
    _ord = ["Time value of money", "Bond valuation", "Stock valuation", "Risk and return", "Cost of capital", "Capital budgeting", "Capital structure", "Payout policy", "Working capital"]
    tp = st.selectbox("Topic", sorted({d['topic'] for d in DRILLS}, key=lambda t: _ord.index(t) if t in _ord else 99), key="pr_topic")
    dl = [d for d in DRILLS if d["topic"] == tp]
    d = st.selectbox("Problem", dl, format_func=lambda x: x["title"], key="pr_d")
    card(d["text"], "org")
    st.markdown("**Given**")
    st.dataframe(pd.DataFrame([(l, fmt(v, f)) for l, v, f in d["inp"]], columns=["Item", "Value"]), hide_index=True, width="stretch")
    for i, s in enumerate(d["steps"], 1):
        c1, c2, c3 = st.columns([3, 1.4, 1.2])
        c1.markdown(f"**Step {i}.** {s['label']}")
        pct = s["fmt"].endswith("%")
        val = c2.number_input("Your answer" + (" (%)" if pct else ""), value=None, format="%.4f", key=f"in_{d['sheet']}_{s['k']}", label_visibility="collapsed")
        if val is not None:
            got = val / 100 if pct else val
            ok = abs(got - s["ans"]) <= max(0.005 * abs(s["ans"]), 0.0006 if pct else 0.01)
            c3.markdown("✅ Correct" if ok else "❌ Try again")
        with st.expander("Hint and worked step"):
            st.markdown(f"*Hint:* {s['hint']}")
            if st.toggle("Show the worked step", key=f"ws_{d['sheet']}_{s['k']}"):
                st.markdown(f"**Answer:** {fmt(s['ans'], s['fmt'])}. {s['why']}")
    card(f"<b>Lesson.</b> {d['lesson']}", "grn")

# ---------------------------------------------------------------- quiz
with tabs[6]:
    st.subheader("Quick quiz")
    qm = st.multiselect("Topics", list(MODNAME), default=list(MODNAME), format_func=lambda k: MODNAME[k], key="qz_mods")
    qs = [q for q in QUIZ if q[0] in qm]
    if st.button("🔀 New set of 5", type="primary") or "qset" not in ss:
        ss.qset = random.sample(qs, min(5, len(qs))) if qs else []
        for k in [k for k in ss if str(k).startswith("qz_ans_")]: del ss[k]
    score = 0
