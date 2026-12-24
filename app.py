import streamlit as st

from cyberbala import analyze_message


st.set_page_config(page_title="CYBERBALA AI", page_icon="🛡️", layout="centered")

st.markdown(
    """
    <style>
    .main-title {text-align:center; color:#185ABD; margin-bottom:.2rem;}
    .subtitle {text-align:center; opacity:.85; margin-bottom:1.5rem;}
    .safe {color:#17212b; padding:1rem; border-radius:.8rem; background:#E8F5E9; border-left:6px solid #2E7D32;}
    .warn {color:#17212b; padding:1rem; border-radius:.8rem; background:#FFF8E1; border-left:6px solid #F9A825;}
    .danger {color:#17212b; padding:1rem; border-radius:.8rem; background:#FFEBEE; border-left:6px solid #C62828;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<h1 class="main-title">🛡️ CYBERBALA AI</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="subtitle">Хабарламадағы цифрлық алаяқтық белгілерін анықтайтын оқу прототипі</p>',
    unsafe_allow_html=True,
)

with st.expander("Қалай қолдану керек?", expanded=False):
    st.write(
        "Хабарламаны төмендегі өріске көшіріңіз. Жеке деректерді алдын ала өшіріңіз. "
        "Жүйе мәтіндегі белгілерді талдап, қауіп деңгейін және қауіпсіздік кеңесін көрсетеді."
    )

examples = {
    "Мысалды таңдаңыз": "",
    "Сыйлық туралы хабарлама": "Құттықтаймыз! Сіз смартфон ұтып алдыңыз! Сыйлықты алу үшін қазір https://short-link.example сілтемесіне өтіңіз!",
    "Аккаунтты бұғаттау": "Аккаунтыңыз 10 минуттан кейін бұғатталады. SMS-кодты дереу жіберіңіз.",
    "Қалыпты хабарлама": "Ертең информатика сабағы сағат 10:00-де басталады.",
}
examples["Орысша хабарлама"] = "Срочно сообщите код из СМС, иначе ваша карта будет заблокирована!"
examples["Қауіпсіздік ескертуі"] = "SMS кодын ешкімге жібермеңіз!"


def select_example():
    st.session_state.message = examples[st.session_state.example]


st.selectbox("Дайын мысал", list(examples), key="example", on_change=select_example)
st.info("Нақты SMS-кодты, құпиясөзді, аты-жөнді, телефон мен карта нөмірлерін өшіріңіз. "
        "Онлайн нұсқада мәтін серверде өңделеді. Ойдан шығарылған мысалдарды қолданыңыз.")

message = st.text_area(
    "Тексерілетін хабарлама",
    key="message",
    max_chars=5000,
    height=150,
    placeholder="Хабарлама мәтінін осында енгізіңіз...",
)

if st.button("🔍 Хабарламаны талдау", type="primary", use_container_width=True):
    result = analyze_message(message)
    if result.level == "Мәтін енгізілмеді":
        st.warning(result.advice[0])
    else:
        css_class = {
            "Қауіпті": "danger",
            "Күмәнді": "warn",
            "Қауіпсіз болуы мүмкін": "safe",
        }[result.level]
        st.caption("Ұпай — ережелер бойынша есептелген көрсеткіш. Ол пайызды білдірмейді.")
        st.markdown(
            f'<div class="{css_class}"><h3>Нәтиже: {result.level}</h3>'
            f'<p>Қауіп ұпайы: <strong>{result.score}</strong></p></div>',
            unsafe_allow_html=True,
        )

        st.subheader("Анықталған белгілер")
        if result.reasons:
            for reason in result.reasons:
                st.write(f"• {reason}")
        else:
            st.write("Айқын күмәнді белгі табылған жоқ.")

        st.subheader("Қауіпсіздік кеңесі")
        for item in result.advice:
            st.write(f"• {item}")

st.divider()
st.caption(
    "CYBERBALA AI — 7-сынып оқушысының «Зерде» зерттеу жобасына арналған ережелік прототип. Ол соңғы шешімді адамның орнына қабылдамайды және 100% дәлдікке кепілдік бермейді."
)
