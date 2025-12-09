from Information_Extraction.api.nlp_api import analyze_text, analyze_sentence, get_keywords_only


def main():
    print("__________________________analyze_text__________________________")
    text = "Climate change is accelerating due to human activities."
    result = analyze_text(text)
    print(result)

    print("__________________________analyze_sentence__________________________")
    text = "The Eiffel Tower is located in Berlin."
    result = analyze_sentence(text)
    print(result)

    print("__________________________get_keywords__________________________")
    text = "In quantum mechanics, particles can exist in multiple states simultaneously."
    result = get_keywords_only(text)
    print(result)

    print("__________________________more tests__________________________")
    text = "Romanian teens accused of rape attempt that sparked riots have charges dropped."
    result = analyze_text(text)
    print(result)

    print("__________________________more tests__________________________")
    text = "Lightning detected on Mars by Nasa rover, scientists believe."
    result = analyze_text(text)
    print(result)


if __name__ == "__main__":
    main()
