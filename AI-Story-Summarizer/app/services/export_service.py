"""
Export service: Export summaries to PDF, DOCX, TXT, Markdown, JSON.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

from app.core.exceptions import ExportError


class ExportService:
    """Exports summary content to various file formats."""

    def export(self, file_path: str, content: str, title: str, fmt: str, metadata: Dict[str, Any] = None) -> None:
        """Dispatch export to the appropriate method based on format."""
        fmt_lower = fmt.lower()
        if "pdf" in fmt_lower:
            self.to_pdf(file_path, content, title, metadata)
        elif "word" in fmt_lower or "docx" in fmt_lower:
            self.to_docx(file_path, content, title, metadata)
        elif "markdown" in fmt_lower or ".md" in fmt_lower:
            self.to_markdown(file_path, content, title, metadata)
        elif "json" in fmt_lower:
            self.to_json(file_path, content, title, metadata)
        else:
            self.to_txt(file_path, content, title, metadata)

    def to_txt(self, file_path: str, content: str, title: str, metadata: Dict = None) -> None:
        try:
            path = Path(file_path)
            header = f"{'='*60}\n{title}\n{'='*60}\n"
            if metadata:
                for k, v in metadata.items():
                    header += f"{k}: {v}\n"
                header += "=" * 60 + "\n"
            path.write_text(header + "\n" + content, encoding="utf-8")
        except Exception as e:
            raise ExportError(f"TXT export failed: {e}") from e

    def to_markdown(self, file_path: str, content: str, title: str, metadata: Dict = None) -> None:
        try:
            path = Path(file_path)
            header = f"# {title}\n\n"
            if metadata:
                header += "---\n"
                for k, v in metadata.items():
                    header += f"**{k}:** {v}\n\n"
                header += "---\n\n"
            path.write_text(header + content, encoding="utf-8")
        except Exception as e:
            raise ExportError(f"Markdown export failed: {e}") from e

    def to_json(self, file_path: str, content: str, title: str, metadata: Dict = None) -> None:
        try:
            data = {
                "title": title,
                "content": content,
                "exported_at": datetime.utcnow().isoformat(),
                **(metadata or {}),
            }
            Path(file_path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception as e:
            raise ExportError(f"JSON export failed: {e}") from e

    def to_docx(self, file_path: str, content: str, title: str, metadata: Dict = None) -> None:
        try:
            from docx import Document
            from docx.shared import Pt, RGBColor
            doc = Document()
            # Title
            heading = doc.add_heading(title, level=1)
            heading.runs[0].font.color.rgb = RGBColor(0x6C, 0x63, 0xFF)
            # Metadata
            if metadata:
                for k, v in metadata.items():
                    p = doc.add_paragraph()
                    run = p.add_run(f"{k}: {v}")
                    run.bold = True
                    run.font.size = Pt(10)
            doc.add_paragraph()
            # Content (parse markdown-like)
            for line in content.split("\n"):
                if line.startswith("## "):
                    doc.add_heading(line[3:], level=2)
                elif line.startswith("# "):
                    doc.add_heading(line[2:], level=1)
                elif line.startswith("**") and line.endswith("**"):
                    p = doc.add_paragraph()
                    p.add_run(line[2:-2]).bold = True
                elif line.strip() == "":
                    doc.add_paragraph()
                else:
                    doc.add_paragraph(line)
            doc.save(file_path)
        except ImportError:
            raise ExportError("python-docx not installed. Run: pip install python-docx")
        except Exception as e:
            raise ExportError(f"DOCX export failed: {e}") from e

    def to_pdf(self, file_path: str, content: str, title: str, metadata: Dict = None) -> None:
        try:
            from fpdf import FPDF

            class PDF(FPDF):
                def header(self):
                    self.set_font("Helvetica", "B", 16)
                    self.set_text_color(108, 99, 255)
                    self.cell(0, 10, title[:80], ln=True, align="C")
                    self.set_text_color(0, 0, 0)
                    self.ln(4)

                def footer(self):
                    self.set_y(-15)
                    self.set_font("Helvetica", "I", 8)
                    self.set_text_color(128, 128, 128)
                    self.cell(0, 10, f"Page {self.page_no()} — AI Story & Movie Summarizer", align="C")

            pdf = PDF()
            pdf.set_auto_page_break(auto=True, margin=15)
            pdf.add_page()
            pdf.set_font("Helvetica", size=11)

            if metadata:
                pdf.set_font("Helvetica", "B", 10)
                pdf.set_text_color(100, 100, 100)
                for k, v in metadata.items():
                    pdf.cell(0, 6, f"{k}: {v}", ln=True)
                pdf.ln(4)
                pdf.set_text_color(0, 0, 0)
                pdf.set_font("Helvetica", size=11)

            for line in content.split("\n"):
                line = line.strip()
                if not line:
                    pdf.ln(4)
                    continue
                # Handle markdown headings
                if line.startswith("## "):
                    pdf.set_font("Helvetica", "B", 13)
                    pdf.set_text_color(108, 99, 255)
                    pdf.multi_cell(0, 8, line[3:])
                    pdf.set_text_color(0, 0, 0)
                    pdf.set_font("Helvetica", size=11)
                elif line.startswith("# "):
                    pdf.set_font("Helvetica", "B", 15)
                    pdf.set_text_color(78, 69, 225)
                    pdf.multi_cell(0, 10, line[2:])
                    pdf.set_text_color(0, 0, 0)
                    pdf.set_font("Helvetica", size=11)
                elif line.startswith("**") and line.endswith("**"):
                    pdf.set_font("Helvetica", "B", 11)
                    pdf.multi_cell(0, 7, line[2:-2])
                    pdf.set_font("Helvetica", size=11)
                else:
                    # Remove remaining markdown bold markers
                    clean = line.replace("**", "")
                    try:
                        pdf.multi_cell(0, 7, clean)
                    except Exception:
                        pdf.multi_cell(0, 7, clean.encode("latin-1", "replace").decode("latin-1"))

            pdf.output(file_path)
        except ImportError:
            raise ExportError("fpdf2 not installed. Run: pip install fpdf2")
        except Exception as e:
            raise ExportError(f"PDF export failed: {e}") from e
