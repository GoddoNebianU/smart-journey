from app.core.rag import KnowledgeBuilder
from app.config import settings


def main():
    builder = KnowledgeBuilder()
    builder.build(raw_data_dir=settings.DATA_RAW_PATH)
    print("Knowledge base built.")


if __name__ == "__main__":
    main()
