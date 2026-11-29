import streamlit as st
import os
from openai import OpenAI
from dotenv import load_dotenv
from tavily import TavilyClient
from pypdf import PdfReader
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from xml.sax.saxutils import escape
if "saved_reports" not in st.session_state:
 st.session_state.saved_reports = []

load_dotenv()
tavily_api_key = os.getenv("TAVILY_API_KEY")

tavily = TavilyClient(
    api_key=tavily_api_key
)
client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

st.set_page_config(
    page_title="Construct AI",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
.stApp {
    background-color: #f3f5f9;
}
[data-testid="stSidebar"] {
    background-color: #142b43;
}
[data-testid="stSidebar"] * {
    color: white;
}
.main-title {
    background: linear-gradient(120deg, #173b59, #34749b);
    padding: 45px;
    border-radius: 18px;
    color: white;
    margin-bottom: 30px;
}
.main-title h1 {
    color: white;
    font-size: 42px;
}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("🏗️ Construct AI")
st.sidebar.caption("Интеллектуальная платформа строительства")
st.sidebar.divider()

def go_to_project():
    st.session_state["page"] = "Проверка проекта"


if "page" not in st.session_state:
    st.session_state["page"] = "Главная"

page = st.sidebar.radio(
    "ГЛАВНОЕ МЕНЮ",
    [
    "Главная",
    "AI Assistant",
    "Проверка проекта",
    "Поиск нормативов",
    "Мои отчёты"
],
    key="page"
)

if page == "Главная":
    st.markdown("""
    <div class="main-title">
        <h1>Construct AI</h1>
        <p>Интеллектуальная платформа для анализа
        архитектурных и строительных проектов
        по нормативам Республики Казахстан.</p>
    </div>
    """, unsafe_allow_html=True)

    st.header("Возможности платформы")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("📐 Проверка проекта")
        st.write("Анализ параметров здания.")

    with col2:
        st.subheader("📚 Строительные нормы")
        st.write("Поиск требований и нормативов.")

    with col3:
        st.subheader("📄 Отчёты")
        st.write("Сохранение результатов анализа.")

    st.divider()
    st.subheader("Начать работу")

    st.button(
    "Перейти к проверке проекта",
    type="primary",
    on_click=go_to_project
)

elif page == "AI Assistant":
    st.title("🤖 Construct AI Assistant")
    st.write("Ваш интеллектуальный помощник по архитектуре и строительству.")

    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []

    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    prompt = st.chat_input("Задайте вопрос по архитектуре и строительству...")

    if prompt:
        st.session_state.chat_messages.append(
            {"role": "user", "content": prompt}
        )

        with st.chat_message("user"):
            st.write(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Construct AI думает..."):
                try:
                 response = client.responses.create(
                    model="openrouter/free",
                        instructions=(
                            "Ты Construct AI — помощник архитектора и строителя. "
                            "Отвечай на русском языке. "
                            "Помогай с архитектурой, проектированием, "
                            "строительными технологиями и нормативами Казахстана. "
                            "Не выдумывай номера СН, СП и ГОСТ. "
                            "Если нормативный источник не предоставлен, "
                            "честно сообщай об этом."
                        ),
                        input=st.session_state.chat_messages
                    )

                 answer = response.output_text

                except Exception as e:
                    answer = f"Ошибка подключения к AI: {e}"

            st.write(answer)

        st.session_state.chat_messages.append(
            {"role": "assistant", "content": answer}
        )

elif page == "Проверка проекта":
    st.title("📐 Проверка проекта")
    st.write("Введите параметры здания для предварительного анализа.")

    st.subheader("📄 Загрузка архитектурного проекта")

extracted_text = ""
uploaded_file = st.file_uploader(
    "Загрузите проект в формате PDF",
    type=["pdf"]
)

if uploaded_file is not None:
    try:
        pdf_reader = PdfReader(uploaded_file)

        extracted_text = ""

        for page_number, page in enumerate(pdf_reader.pages):
            page_text = page.extract_text() or ""
            extracted_text += page_text + "\n"

        if extracted_text.strip():
            st.success("PDF успешно загружен!")
            st.write(f"Количество страниц: {len(pdf_reader.pages)}")

            with st.expander("Посмотреть извлечённый текст"):
                st.text(extracted_text[:10000])
        else:
            st.warning(
                "Текст не найден. Возможно, PDF содержит только сканированные изображения."
            )

    except Exception as e:
        st.error(f"Не удалось прочитать PDF: {e}")
with st.form("project_form"):
        name = st.text_input("Название проекта")
        building_type = st.selectbox(
            "Тип здания",
            ["Жилое", "Общественное", "Промышленное"]
        )
        floors = st.number_input("Количество этажей", 1, 100, 5)
        area = st.number_input("Общая площадь (м²)", 1.0, 100000.0, 1000.0)
        height = st.number_input("Высота здания (м)", 1.0, 500.0, 15.0)

        submitted = st.form_submit_button("Проверить проект")

if submitted:
    st.success("Данные проекта приняты.")

    st.subheader("📋 Параметры проекта")
    st.write("Название:", name)
    st.write("Тип здания:", building_type)
    st.write("Этажность:", floors)
    st.write("Площадь:", area, "м²")
    st.write("Высота:", height, "м")

    st.subheader("🤖 AI-анализ архитектурного проекта")

    if extracted_text.strip():
        pdf_content = extracted_text[:12000]
    else:
        pdf_content = "PDF не загружен. Выполни предварительный анализ только по параметрам здания."

    prompt = f"""
    Проанализируй архитектурный проект.

    ДАННЫЕ ЗДАНИЯ:
    Название: {name}
    Тип: {building_type}
    Этажность: {floors}
    Общая площадь: {area} м2
    Высота: {height} м

    ТЕКСТ ИЗ PDF:
    {pdf_content}

    Подготовь структурированный предварительный анализ на русском языке:

    1. Краткое описание проекта.
    2. Проверка согласованности параметров.
    3. Обнаруженные потенциальные проблемы.
    4. Недостающие проектные данные.
    5. Рекомендации по дальнейшей проверке.

    Для каждого замечания укажи один статус:
    - Соответствует
    - Не соответствует
    - Недостаточно данных

    Не выдумывай строительные нормы, номера СН, СП и пункты документов.
    Не утверждай соответствие нормативам без проверяемого источника.
    Если данных недостаточно, прямо укажи это.
    """

    try:
        with st.spinner("AI анализирует проект..."):
            response = client.responses.create(
                model="openrouter/free",
                instructions="Ты Construct AI — технический помощник архитектора. Анализируй внимательно и не выдумывай факты.",
                input=prompt
            )

        st.success("AI-анализ завершён!")
        st.markdown(response.output_text)
        pdf_buffer = BytesIO()

        font_path = "C:/Windows/Fonts/arial.ttf"
        pdfmetrics.registerFont(TTFont("Arial", font_path))

        doc = SimpleDocTemplate(
            pdf_buffer,
            pagesize=A4,
            rightMargin=40,
            leftMargin=40,
            topMargin=40,
            bottomMargin=40
        )

        styles = getSampleStyleSheet()

        styles.add(ParagraphStyle(
            name="Russian",
            fontName="Arial",
            fontSize=10,
            leading=15,
            spaceAfter=8
        ))

        styles["Title"].fontName = "Arial"
        styles["Title"].fontSize = 18
        styles["Title"].leading = 22

        styles.add(ParagraphStyle(
            name="Section",
            fontName="Arial",
            fontSize=13,
            leading=17,
            spaceBefore=12,
            spaceAfter=8
        ))

        report_content = [
            Paragraph(
                "CONSTRUCT AI — ОТЧЁТ АНАЛИЗА ПРОЕКТА",
                styles["Title"]
            ),
            Spacer(1, 20)
        ]

        for line in response.output_text.splitlines():
            line = line.strip()

            if not line:
                report_content.append(Spacer(1, 6))
                continue

            clean_line = escape(line)

            if line.startswith("### "):
                report_content.append(
                    Paragraph(escape(line[4:]), styles["Section"])
                )
            elif line.startswith("## "):
                report_content.append(
                    Paragraph(escape(line[3:]), styles["Section"])
                )
            elif line.startswith("# "):
                report_content.append(
                    Paragraph(escape(line[2:]), styles["Section"])
                )
            elif line.startswith("- ") or line.startswith("* "):
                report_content.append(
                    Paragraph("• " + escape(line[2:]), styles["Russian"])
                )
            else:
                report_content.append(
                    Paragraph(clean_line, styles["Russian"])
                )

        doc.build(report_content)
        pdf_buffer.seek(0)

        if "saved_reports" not in st.session_state:
            st.session_state.saved_reports = []

        st.session_state.saved_reports.append(
            pdf_buffer.getvalue()
        )
 
        st.download_button(
                label="📄 Скачать отчёт в PDF",
                data=pdf_buffer,
                file_name="Construct_AI_Report.pdf",
                mime="application/pdf"
            )

    except Exception as e:
       st.error(f"Ошибка AI-анализа: {e}")
        
elif page == "Поиск нормативов":

    st.subheader("Официальные источники")

    st.link_button(
        "Открыть каталог строительных норм РК",
        "https://new-shop.ksm.kz/egfntd/ntdgo/kds/"
    )

    st.link_button(
        "Информация КазНИИСА о нормативных документах",
        "https://kazniisa.kz/centres/center-for-regulation-in-construction"
    )

    st.caption(
        "Перед применением проверяйте актуальность документа, "
        "его редакцию и статус действия."
    )
    st.title("📚 Поиск строительных нормативов")

    st.write(
        "Введите тему или вопрос. Construct AI поможет определить "
        "нормативные требования, которые необходимо проверить."
    )

    query = st.text_input(
        "Тема поиска",
        placeholder="Например: пожарная безопасность общественного здания"
    )
            

    if st.button("Найти", type="primary"):
        if query.strip():
            with st.spinner("Ищем нормативные документы и анализируем источники..."):
                try:
                    # 1. Поиск в интернете через Tavily
                # 1. Поиск строительных нормативов
                    # Единый поиск строительных норм и их юридического статуса
                        st.write("Этап 1: начинаем поиск Tavily")
                        search_results = tavily.search(
                        query=(
                            f"{query} СН РК СП РК строительные нормы "
                            "официальный документ статус действия "
                            "утратил силу изменения приказ Казахстан"
                        ),
                        search_depth="basic",
                        max_results=5,
                        include_domains=[
                            "egfntd.kz",
                            "new-shop.ksm.kz",
                            "kazniisa.kz",
                            "adilet.zan.kz",
                            "gov.kz"
                        ]
                    ) 
                        st.write("Этап 2: поиск Tavily завершён")

                    # Получаем найденные источники
                        results = search_results.get("results", [])
                        if not results:
                            st.warning(
                            "По заданной теме не удалось найти источники. "
                            "Попробуйте изменить формулировку запроса."
                        )
                        else:
                            # 2. Собираем найденные материалы
                            # Фильтрация найденных источников
                            relevant_results = []

                            irrelevant_keywords = [
                            "энергетических предприятий",
                            "вооруженных сил",
                            "склады нефти",
                            "нефтепродуктов",
                            "жилых зданий",
                            "реконструкции жилых зданий"
                        ]

                            for item in results:
                                title = item.get("title", "").lower()
                                content = item.get("content", "").lower()
                                combined_text = title + " " + content

                                # Исключаем явно неподходящие документы
                                if any(
                                    word in combined_text
                                    for word in irrelevant_keywords
                                ):
                                    continue

                                relevant_results.append(item)

                    # Формируем материалы для AI
                            sources_text = ""

                            for i, item in enumerate(relevant_results, 1):
                              sources_text += (
                                f"\nИсточник {i}\n"
                                f"Название: {item.get('title', 'Без названия')}\n"
                                f"Ссылка: {item.get('url', '')}\n"
                                f"Содержание: {item.get('content', '')[:2500]}\n"
                            )
                        
                            if not relevant_results:
                                st.warning(
                                "Не удалось найти достаточно релевантных "
                                "источников. Попробуйте изменить запрос."
                            )
                                st.stop()

                        # 3. Передаём материалы AI для анализа
                        st.write("Этап 3: отправляем материалы в AI")
                        response = client.responses.create(
                            model="openrouter/free",
                            instructions=(
    "Ты — экспертный помощник по строительным нормативам "
    "Республики Казахстан.\n\n"

    "СТРОГИЕ ПРАВИЛА:\n"
    "1. Используй только информацию из предоставленных источников.\n"
    "2. Не придумывай номера СН РК, СП РК, СНиП, "
    "названия документов и номера пунктов.\n"
    "3. Не называй документ действующим, если статус "
    "не подтверждён источником.\n"
    "4. Не смешивай документы разных редакций и годов.\n"
    "5. Исключай документы, не относящиеся к запросу.\n"
    "6. Если источник содержит только название документа, "
    "не делай выводов о его конкретных требованиях.\n"
    "7. Если информации недостаточно, напиши: "
    "'Требуется дополнительная проверка'.\n"
    "8. Не называй информацию подтверждённой без прямого "
    "подтверждения в тексте источника.\n\n"
    "9. Проверяй статус нормативного документа по официальной "
"правовой базе adilet.zan.kz.\n"
"10. Если официальный источник прямо указывает, что документ "
"утратил силу, обязательно укажи это.\n"
"11. Если статус действия не найден или не подтверждён, "
"пиши: 'Статус действия не установлен'.\n"
"12. Не определяй актуальность документа только по году "
"его публикации или наличию в каталоге.\n"
"13. Указывай дату отмены или изменения документа только "
"если она прямо подтверждена источником.\n\n"

   "ФОРМАТ ОТВЕТА:\n\n"

"1. РЕЕСТР НАЙДЕННЫХ НОРМАТИВОВ\n"
"Для каждого документа укажи:\n"
"- Полное название.\n"
"- Обозначение и номер.\n"
"- Дату утверждения.\n"
"- Статус: действует, утратил силу или не установлен.\n"
"- Дату утраты силы, если подтверждена.\n"
"- Документ, которым отменён или заменён, если подтверждено.\n"
"- Последнюю подтверждённую редакцию.\n"
"- Ссылку на официальный источник.\n\n"

"2. ПОДТВЕРЖДЁННЫЕ ТРЕБОВАНИЯ\n"
"Укажи конкретные требования и номера пунктов, "
"только если они присутствуют в найденных материалах.\n\n"

"3. ПРИМЕНИМОСТЬ К ПРОЕКТУ\n"
"Объясни, к каким типам зданий и проектным решениям "
"относится документ. Не делай выводов без доказательств.\n\n"

"4. УТРАТИВШИЕ СИЛУ ДОКУМЕНТЫ\n"
"Отдельно перечисли отменённые документы и подтверждённые "
"документы, которыми они заменены.\n\n"

"5. ЧТО ТРЕБУЕТ ПРОВЕРКИ\n"
"Перечисли недостающие сведения, неподтверждённые пункты "
"и документы, полные тексты которых не найдены.\n\n"

"6. ОФИЦИАЛЬНЫЕ ИСТОЧНИКИ\n"
"Приведи прямые ссылки на найденные документы. "
"Отделяй официальные государственные источники "
"от сторонних публикаций.\n\n"

"В конце добавь предупреждение: "
"Предварительный AI-анализ не является официальным "
"заключением о соответствии проекта строительным нормам.\n\n"

    "Отвечай на русском языке. "
    "Не выдавай предварительный анализ за официальное "
    "заключение о соответствии проекта нормам."
),
                            input=(
                                f"Запрос пользователя: {query}\n\n"
                                f"Найденные материалы:\n{sources_text}\n\n"
                                "Проанализируй найденные источники. "
                                "Укажи названия документов, подтверждённые "
                                "требования и то, что ещё необходимо проверить."
                            )
                        )

                        # 4. Показываем результат
                        st.subheader("Результат поиска и AI-анализа")
                        st.markdown(response.output_text)

                        st.subheader("Найденные источники")

                        for i, item in enumerate(results, 1):
                            title = item.get("title", "Источник без названия")
                            url = item.get("url", "")
                            content = item.get("content", "")

                            st.markdown(f"**{i}. [{title}]({url})**")
                            st.caption(content[:700])

                        # 5. Сохраняем отдельно от PDF-отчётов
                        if "norm_search_history" not in st.session_state:
                            st.session_state.norm_search_history = []

                        st.session_state.norm_search_history.append(
                            response.output_text
                        )

                        st.info(
                            "Проверяйте полные тексты документов, "
                            "их редакции и статус действия в официальных источниках."
                        )

                except Exception as e:
                    st.error(f"Ошибка поиска нормативов: {e}")

        else:
            st.warning("Введите тему для поиска.")

elif page == "Мои отчёты":
    st.title("📄 Мои отчёты")

    if "saved_reports" not in st.session_state:
        st.session_state.saved_reports = []

    if not st.session_state.saved_reports:
        st.info(
            "Пока нет сохранённых отчётов. "
            "Сначала выполните анализ проекта."
        )
    else:
        st.subheader("История проверок проектов")

        for index, report in enumerate(
            st.session_state.saved_reports
        ):
            st.download_button(
                label=f"📥 Скачать отчёт №{index + 1}",
                data=report,
                file_name=f"Construct_AI_Report_{index + 1}.pdf",
                mime="application/pdf",
                key=f"project_report_{index}"
            )

st.divider()
st.caption("© 2026 Construct AI | Интеллектуальные решения для архитектуры и строительства")