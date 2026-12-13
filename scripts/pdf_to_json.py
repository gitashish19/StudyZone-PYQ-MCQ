
import fitz
import re
import json
import hashlib
from pathlib import Path

# ---------------------------------
# PROJECT PATHS
# ---------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

PDF_FOLDER = BASE_DIR / "data" / "raw_pdfs"
OUTPUT_FOLDER = BASE_DIR / "data" / "questions"

OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_FOLDER / "geography.json"
REVIEW_FILE = OUTPUT_FOLDER / "geography_review.json"


# ---------------------------------
# EXTRACT TEXT IN COLUMN ORDER
# ---------------------------------
def extract_pdf_text(pdf_path):

    document = fitz.open(pdf_path)
    all_text = []

    for page_number, page in enumerate(document, start=1):

        blocks = page.get_text("blocks")

        left_column = []
        right_column = []

        midpoint = page.rect.width / 2

        for block in blocks:

            x0, y0, x1, y1, text = block[:5]

            if not text.strip():
                continue

            if x0 < midpoint:
                left_column.append((y0, text))
            else:
                right_column.append((y0, text))

        left_column.sort(key=lambda x: x[0])
        right_column.sort(key=lambda x: x[0])

        page_text = "\n".join(
            text for _, text in left_column
        )

        page_text += "\n"

        page_text += "\n".join(
            text for _, text in right_column
        )

        # Preserve original PDF page number
        all_text.append(
            f"\n[[PDF_PAGE:{page_number}]]\n{page_text}"
        )

    document.close()

    return "\n".join(all_text)
# ---------------------------------
# CLEAN TEXT
# ---------------------------------

def clean_text(text):

    text = text.replace("\u00a0", " ")
    text = re.sub(r'[ \t]+', ' ', text)

    return text.strip()


# ---------------------------------
# CREATE QUESTION ID
# ---------------------------------

def create_question_id(question, options):

    content = question + json.dumps(
        options,
        sort_keys=True,
        ensure_ascii=False
    )

    return hashlib.sha256(
        content.lower().encode("utf-8")
    ).hexdigest()


# ---------------------------------
# PARSE QUESTION BLOCK
# ---------------------------------

def parse_question(block, subject, source_pdf):

    answer_match = re.search(
        r'\bAns\.?\s*\(([a-d])\)\s*[:：]?',
        block,
        re.IGNORECASE
    )

    if not answer_match:
        return None

    before_answer = block[:answer_match.start()]
    explanation = block[answer_match.end():].strip()

    option_matches = list(
        re.finditer(
            r'\(([a-d])\)',
            before_answer,
            re.IGNORECASE
        )
    )

    if len(option_matches) != 4:
        return None

    question = clean_text(
        before_answer[:option_matches[0].start()]
    )

    # Remove question number
    question = re.sub(
        r'^\s*\d+\.\s*',
        '',
        question
    ).strip()

    if len(question) < 5:
        return None

    options = {}

    option_letters = ["A", "B", "C", "D"]

    for index, match in enumerate(option_matches):

        start = match.end()

        if index < 3:
            end = option_matches[index + 1].start()
        else:
            end = len(before_answer)

        option_text = clean_text(
            before_answer[start:end]
        )

        # Remove exam information that sometimes follows option D
        if index == 3:
            option_text = re.split(
                r'\n\s*(?=(?:NTA|UGC|UP|Haryana|RPSC|DSSSB|'
                r'BPSC|MPPSC|HPSC|HPPSC|JSSC|Odisha|Tamilnadu)\b)',
                option_text,
                maxsplit=1,
                flags=re.IGNORECASE
            )[0].strip()

        if not option_text:
            return None

        options[option_letters[index]] = option_text

    correct_answer = answer_match.group(1).upper()

    if len(options) != 4:
        return None

    if not explanation:
        return None

    question_id = create_question_id(
        question,
        options
    )

    return {
        "id": question_id,
        "subject": subject,
        "question": question,
        "options": options,
        "correct_answer": correct_answer,
        "explanation": clean_text(explanation),
        "source_pdf": source_pdf,
        "verified": False
    }


# ---------------------------------
# SPLIT AND PARSE ALL QUESTIONS
# ---------------------------------
# Main Topic -> Subtopic -> Starting Page
TOPIC_INDEX = [
    (9, "Geography - Meaning and Scope", "Meaning and Scope"),
    (27, "Physical Geography", "Solar System – Introduction"),
    (33, "Physical Geography", "Origin of Earth"),
    (40, "Physical Geography", "Motion of Earth"),
    (44, "Physical Geography", "Solar Eclipse and Lunar Eclipse"),
    (46, "Physical Geography", "Latitudes and Longitudes"),
    (53, "Physical Geography", "GIS, GPS, Prime Meridian and Time"),

    (98, "Lithosphere", "Internal Structure of Earth"),
    (105, "Lithosphere", "Types of Rocks"),
    (117, "Lithosphere", "Volcanic Activity and Volcanoes"),
    (126, "Lithosphere", "Earthquakes"),
    (133, "Lithosphere", "Distribution of Continents and Oceans"),
    (140, "Lithosphere", "Mountains and Plate Tectonics"),
    (160, "Lithosphere", "Plateaus"),
    (162, "Lithosphere", "Plains"),
    (163, "Lithosphere", "Weathering and Erosion"),
    (171, "Lithosphere", "Cycle of Erosion"),
    (178, "Lithosphere", "Rivers, Winds and Glaciers"),

    (214, "Atmosphere", "Composition and Structure"),
    (235, "Atmosphere", "Insolation"),
    (244, "Atmosphere", "Distribution of Temperature"),
    (256, "Atmosphere", "Pressure Belts and Planetary Winds"),
    (282, "Atmosphere", "Monsoon"),
    (286, "Atmosphere", "Precipitation and Rainfall"),
    (301, "Atmosphere", "Climatic Regions"),

    (313, "Hydrosphere", "Relief of Ocean Bottom"),
    (339, "Hydrosphere", "Ocean Temperature and Salinity"),
    (352, "Hydrosphere", "Ocean Currents"),
    (368, "Hydrosphere", "Tides"),

    (378, "Biosphere", "Meaning and Concept"),
    (385, "Biosphere", "Concept of Ecosystem"),
    (393, "Biosphere", "Biosphere as Ecosystem"),
    (405, "Biosphere", "Bio Succession"),
    (410, "Biosphere", "Important Biomes of the World"),

    (425, "Human and Settlement Geography", "Meaning and Scope"),
    (466, "Human and Settlement Geography", "Huntington and Brunhes"),
    (468, "Human and Settlement Geography", "Environmental Determinism"),
    (475, "Human and Settlement Geography", "Possibilism"),
    (482, "Human and Settlement Geography", "Population Growth"),
    (504, "Human and Settlement Geography", "Demographic Transition"),
    (513, "Human and Settlement Geography", "Human Races"),
    (524, "Human and Settlement Geography", "Distribution of Human Races"),
    (540, "Human and Settlement Geography", "Human Settlements"),
    (543, "Human and Settlement Geography", "Settlement Types and Patterns"),
    (548, "Human and Settlement Geography", "Rural and Urban Settlements"),
    (560, "Human and Settlement Geography","The Classification of cities in India and Urbanization in Developed and Developing Countries"),
    (573, "Human and Settlement Geography", "Megacities"),

    (576, "Economic Geography", "Meaning, Scope and Theories"),
    (599, "Economic Geography", "Economic Activities"),
    (611, "Economic Geography", "Agricultural Products"),
    (637, "Economic Geography", "Energy and Mineral Resources"),
    (658, "Economic Geography", "Industrial Localization"),
    (667, "Economic Geography", "Industrial Regions"),
    (680, "Economic Geography", "Trade Routes and Ports"),

    (695, "Indian Geography", "Location and Extent"),
    (711, "Indian Geography", "International Borders"),
    (718, "Indian Geography", "Indian Ocean"),
    (720, "Indian Geography", "Physical Features and Drainage"),
    (789, "Indian Geography", "Precipitation and Rainfall"),
    (808, "Indian Geography", "Vegetation"),
    (833, "Indian Geography", "Climate and Forest Resources"),
    (847, "Indian Geography", "Agriculture"),
    (869, "Indian Geography", "Agricultural Regions"),
    (873, "Indian Geography", "Mineral and Energy Resources"),
    (893, "Indian Geography", "Energy Crisis"),
    (897, "Indian Geography", "Industries"),
    (905, "Indian Geography", "Industrial Regions"),
    (908, "Indian Geography", "Population"),
    (925, "Indian Geography", "Population Policy"),
    (934, "Indian Geography", "Urbanization"),
    (939, "Indian Geography", "Rail and Road Transport"),
    (945, "Indian Geography", "Foreign Trade"),
    (946, "Indian Geography", "Megacities and Important Ports"),

    (950, "Miscellaneous", "Miscellaneous")
]


def get_topic_by_page(page_number):

    selected = None

    for start_page, main_topic, subtopic in TOPIC_INDEX:

        if page_number >= start_page:
            selected = {
                "main_topic": main_topic,
                "subtopic": subtopic
            }
        else:
            break

    return selected
def process_pdf(pdf_path):

    print(f"\nReading: {pdf_path.name}")

    text = extract_pdf_text(pdf_path)

    question_pattern = re.compile(
        r'(?m)^[ \t]*(\d{1,4})\.[ \t]+'
    )

    page_pattern = re.compile(
        r'\[\[PDF_PAGE:(\d+)\]\]'
    )

    question_matches = list(
        question_pattern.finditer(text)
    )

    page_matches = list(
        page_pattern.finditer(text)
    )

    extracted = []
    review = []

    page_index = 0
    current_page = None

    for index, match in enumerate(question_matches):

        # Find the PDF page on which this question starts
        while (
            page_index < len(page_matches)
            and page_matches[page_index].start() <= match.start()
        ):
            current_page = int(
                page_matches[page_index].group(1)
            )
            page_index += 1

        question_number = match.group(1)

        if index + 1 < len(question_matches):
            end = question_matches[index + 1].start()
        else:
            end = len(text)

        block = text[match.end():end]

        # Remove page markers from question content
        block = page_pattern.sub("", block).strip()

        record = parse_question(
            block,
            subject="Geography",
            source_pdf=pdf_path.name
        )

        if record:

            topic_info = get_topic_by_page(current_page)

            record["question_number"] = question_number
            record["reference_page"] = current_page

            if topic_info:
                record["main_topic"] = topic_info["main_topic"]
                record["subtopic"] = topic_info["subtopic"]
            else:
                record["main_topic"] = "Uncategorized"
                record["subtopic"] = "Page not indexed"

            extracted.append(record)

        else:

            has_answer = re.search(
                r'\bAns\.?\s*\([a-d]\)',
                block,
                re.IGNORECASE
            )

            has_options = len(re.findall(
                r'\([a-d]\)',
                block,
                re.IGNORECASE
            )) >= 4

            if has_answer or has_options:
                review.append({
                    "question_number": question_number,
                    "source_pdf": pdf_path.name,
                    "reference_page": current_page,
                    "raw_text": block
                })

    print("Extracted:", len(extracted))
    print("Needs review:", len(review))

    return extracted, review
# ---------------------------------
# LOAD EXISTING JSON
# ---------------------------------

def load_existing():

    if not OUTPUT_FILE.exists():
        return []

    with open(OUTPUT_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


# ---------------------------------
# MAIN FUNCTION
# ---------------------------------


def main():

    pdf_files = list(PDF_FOLDER.glob("*.pdf"))

    if not pdf_files:
        print("No PDF found inside data/raw_pdfs")
        return

    existing_questions = load_existing()

    # Keep existing questions and their IDs
    existing_by_id = {
        question["id"]: question
        for question in existing_questions
    }

    new_questions = []
    updated_count = 0
    all_review = []

    for pdf_path in pdf_files:

        extracted, review = process_pdf(pdf_path)

        for question in extracted:

            question_id = question["id"]

            if question_id in existing_by_id:

                # Update topic information in existing question
                old_question = existing_by_id[question_id]

                for field in [
                    "main_topic",
                    "subtopic",
                    "reference_page",
                    "question_number"
                ]:
                    if field in question:
                        old_question[field] = question[field]

                updated_count += 1

            else:

                existing_by_id[question_id] = question
                new_questions.append(question)

        all_review.extend(review)

    updated_questions = list(existing_by_id.values())

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:

        json.dump(
            updated_questions,
            file,
            indent=4,
            ensure_ascii=False
        )

    with open(REVIEW_FILE, "w", encoding="utf-8") as file:

        json.dump(
            all_review,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n-----------------------------")
    print("PDF PROCESSING COMPLETED")
    print("-----------------------------")
    print("New questions:", len(new_questions))
    print("Updated existing questions:", updated_count)
    print("Total questions:", len(updated_questions))
    print("Questions needing review:", len(all_review))
    print("JSON saved at:", OUTPUT_FILE)
    print("Review saved at:", REVIEW_FILE)


if __name__ == "__main__":
    main()
