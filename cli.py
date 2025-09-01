import sys
from smart_librarian.rag import ensure_loaded, retrieve
from smart_librarian.llm import recommend_with_tool

def main():
    if len(sys.argv) < 2:
        print('Ex: python cli.py "Vreau o carte despre prietenie și magie"')
        return
    q = " ".join(sys.argv[1:])
    ensure_loaded()
    cands = retrieve(q, k=5)
    print(recommend_with_tool(q, cands))

if __name__ == "__main__":
    main()
