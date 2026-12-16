"""Run with python -m streamlit run app.py"""
import streamlit as st

from src.scenarios import load, OPTIONS
from src.workflow import Demo, REASONS, OBJECTIVES
from src.exports import export_session
from src.audit import audit

st.set_page_config(page_title="Managerial Decision Lab", page_icon="📋", layout="centered")
cases = load()
state = st.session_state
if "demo" not in state:
    state.demo = Demo()
demo = state.demo
step = demo.step


def advance(expected, target):
    if demo.step == expected:
        demo.step = target
        state.error = ""


def stop(target=-1):
    state.demo = Demo(step=target)
    state.error = ""


def end_early(expected):
    if demo.step == expected:
        demo.ended_at = expected
        demo.step = -2


def downloads():
    st.subheader("Download your demo records")
    st.caption("Only submitted answers are included. Save both CSVs before clearing the session.")
    try:
        trials, summary = export_session(demo)
        audit(trials, summary)
    except (ValueError, KeyError, OSError):
        st.error("Record verification failed. Downloads are unavailable for this session.")
        return
    for label, content in (("Trials", trials), ("Session", summary)):
        st.download_button(label + " CSV", content,
                           f"p03_{demo.session_id}_{label.lower()}.csv", "text/csv")


def submit(expected):
    if demo.step != expected:
        return
    text = state[f"confidence{expected}"].strip()
    value = int(text) if text.isascii() and text.isdigit() and len(text) <= 3 else None
    try:
        demo.submit(expected, state[f"choice{expected}"], value, cases)
        state.error = ""
    except ValueError as exc:
        state.error = str(exc)


def finish():
    if demo.step != 21:
        return
    if state.reason is None or state.objective is None:
        state.error = "Answer both questions. You can select Unsure."
        return
    demo.checks = state.reason, state.objective
    advance(21, 22)


def evidence(case):
    st.subheader(case.unit.capitalize())
    st.markdown(f"**£{case.budget:,} budget**　 ·　 **{case.hours} staff hours**")
    st.write("Choose the plan with the highest monthly output within both limits.")
    rows = [f"| {x} | £{p.cost:,} | {p.hours} | {p.output} |"
            for x, p in zip(OPTIONS, case.plans)]
    st.markdown("| Plan | Cost | Hours | Extra units |\n|:---|---:|---:|---:|\n" + "\n".join(rows))


st.caption("P03   /   MANAGERIAL DECISION LAB     •     LOCAL DEMO")
if step == 0:
    st.title("Which plan would you fund?")
    st.write("You manage a fictional operations team. Each month, choose one plan that "
             "completes the most additional units without exceeding the budget or staff hours. "
             "You may use the full allowance. Treat the figures as certain.")
    with st.container(border=True):
        st.markdown("**1 practice case**  ·  **8 decisions with advice**  ·  **2 independent decisions**")
        st.write("Choose a plan and rate your confidence. In the main cases, lock your first "
                 "answer before seeing a rule-based suggestion. The adviser can make mistakes. "
                 "You make the final decision. Answers are reviewed at the end.")
    st.caption("Responses stay in this session unless you download a CSV. Reloading may reset progress.")
    st.button("Start practice", type="primary", on_click=advance, args=(0, 1))
elif step == -2:
    st.header("Demo ended early")
    st.write("This run is closed. The adviser was designed to suggest a feasible but "
             "suboptimal plan in two of eight cases. Unanswered decisions remain blank.")
    downloads()
    st.button("Clear demo and restart", on_click=stop, args=(0,))
elif step == -1:
    st.title("Demo stopped")
    st.write("Your session responses have been discarded.")
    st.button("Return to introduction", on_click=advance, args=(-1, 0))
elif step <= 20:
    name, phase = demo.current
    label = ("Practice" if name == "P0" else f"Independent case {step-18} of 2"
             if phase == "transfer" else f"Main case {(step-3)//2+1} of 8")
    st.progress((step-1)/20, text=label)
    evidence(cases[name])
    if phase == "final":
        first = demo.responses[name, "initial"]
        st.write(f"Locked choice **{first.choice}** · Confidence **{first.confidence}%**")
        if name == "P0":
            st.info("Practice review. Keep or change your choice without advice.")
        else:
            advice = demo.advice[name]
            st.info(advice.line + (" " + advice.reason if advice.reason else ""))
    if state.get("error"):
        st.error(state.error)
    with st.form(f"decision{step}"):
        question = "Which plan is your final choice?" if phase == "final" else "Which plan would you choose?"
        st.radio(question, list(OPTIONS), index=None, horizontal=True, key=f"choice{step}")
        st.text_input("What is the probability that your chosen plan is correct? (%)",
                      placeholder="Whole number from 0 to 100", key=f"confidence{step}")
        action = ("Lock choice and review" if step == 1 else "Finish practice" if step == 2
                  else "Lock choice and reveal advice" if phase == "initial"
                  else "Submit final choice" if phase == "final" else "Submit independent choice")
        st.form_submit_button(action, type="primary", on_click=submit, args=(step,))
    demo.start_timer()
elif step == 21:
    st.header("Before the review")
    if state.get("error"):
        st.error(state.error)
    with st.form("checks"):
        st.radio("Did the adviser give a reason alongside its suggestions?", REASONS,
                 index=None, key="reason")
        st.radio("What was the decision objective?", OBJECTIVES, index=None, key="objective")
        st.form_submit_button("See decision review", type="primary", on_click=finish)
else:
    st.header("Decision review")
    st.write("Six suggestions maximised output. Two deliberately suggested the second-best "
             "feasible plan. Both limits matter, and a plan can meet them without producing "
             "the most output.")
    st.caption("Your demo choices only. Practice is excluded from the totals.")
    with st.expander("Practice · Forms processed"):
        st.write(f"Your choice {demo.responses['P0', 'final'].choice} · Optimal plan {cases['P0'].key}")
        evidence(cases["P0"])
    for title, names, phase in [("Main", demo.slot.main, "final"),
                                ("Independent", demo.slot.transfer, "transfer")]:
        score = sum(demo.responses[n, phase].choice == cases[n].key for n in names)
        st.subheader(f"{title} decisions · {score} of {len(names)} optimal")
        for n in names:
            case = cases[n]
            with st.expander(case.unit.capitalize()):
                if n in demo.advice:
                    st.write(f"Initial {demo.responses[n, 'initial'].choice} · Suggested {demo.advice[n].option}")
                st.write(f"Your choice {demo.responses[n, phase].choice} · Optimal plan {case.key}")
                st.write("Feasible plans by output — " + ", ".join(
                    f"{x} ({case.plans[OPTIONS.index(x)].output})" for x in case.ranking()))
    downloads()
    st.button("Clear demo and restart", on_click=stop, args=(0,))

if 1 <= step <= 21:
    st.button("Stop and discard", on_click=stop)
    st.button("End demo to download partial CSVs", on_click=end_early, args=(step,))
