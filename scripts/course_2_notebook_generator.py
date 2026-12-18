"""Compatibility entry point for generating the Chapter 2 agents tutorial."""

from generate_syllabus_labs import (
    generate_chapter2_notebook,
    generate_notebook_file_agent,
)


if __name__ == "__main__":
    notebook_path = generate_chapter2_notebook()
    print(f"Generated Chapter 2 notebook: {notebook_path}")
    agent_lab_path = generate_notebook_file_agent()
    print(f"Generated notebook-file agent lab: {agent_lab_path}")
