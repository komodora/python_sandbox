from registry import Data, get_handler, register_handler


@register_handler("pdf")
def export_pdf(data: Data) -> None:
    print(f"Exporting PDF: {data}")


@register_handler("json")
def export_json(data: Data) -> None:
    print(f"Exporting JSON: {data}")


@register_handler("csv")
def export_csv(data: Data) -> None:
    print(f"Exporting CSV: {data}")


def export_data(data: Data, format: str) -> None:  # noqa: A002
    handler = get_handler(format)
    handler(data)


def main() -> None:
    sample_data = {
        "name": "John Doe",
        "age": 30,
        "email": "john.doe@example.com",
    }
    export_data(sample_data, "pdf")
    export_data(sample_data, "json")
    export_data(sample_data, "csv")


if __name__ == "__main__":
    main()
