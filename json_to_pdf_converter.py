#!/usr/bin/env python3
"""
JSON to PDF Converter for Validation Results
Converts validation results JSON to a professional PDF report
"""

import json
import os
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

class ValidationResultsPDFConverter:
    def __init__(self, json_file_path):
        self.json_file_path = json_file_path
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
        
    def setup_custom_styles(self):
        """Setup custom paragraph styles for the report"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        ))
        
        # Subtitle style
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=20,
            textColor=colors.darkblue
        ))
        
        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading3'],
            fontSize=14,
            spaceAfter=12,
            textColor=colors.darkgreen
        ))
        
        # Found field style
        self.styles.add(ParagraphStyle(
            name='FoundField',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=6,
            leftIndent=20,
            textColor=colors.darkgreen
        ))
        
        # Missing field style
        self.styles.add(ParagraphStyle(
            name='MissingField',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=6,
            leftIndent=20,
            textColor=colors.red
        ))
        
        # Summary style
        self.styles.add(ParagraphStyle(
            name='Summary',
            parent=self.styles['Normal'],
            fontSize=12,
            spaceAfter=8,
            textColor=colors.black
        ))

    def load_json_data(self):
        """Load and parse the JSON validation results"""
        try:
            with open(self.json_file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading JSON file: {e}")
            return None

    def create_summary_table(self, data):
        """Create a summary table for all documents"""
        summary_data = [['Document', 'Found Fields', 'Missing Fields', 'Completion Rate']]
        
        for doc in data:
            filename = doc.get('filename', 'Unknown')
            found_count = len(doc.get('validation', {}).get('found_fields', {}))
            missing_count = len(doc.get('validation', {}).get('missing_fields', {}))
            total_fields = found_count + missing_count
            completion_rate = f"{(found_count / total_fields * 100):.1f}%" if total_fields > 0 else "0%"
            
            summary_data.append([
                filename,
                str(found_count),
                str(missing_count),
                completion_rate
            ])
        
        return Table(summary_data, colWidths=[2*inch, 1.5*inch, 1.5*inch, 1.5*inch])

    def create_document_details(self, doc_data):
        """Create detailed section for a single document"""
        story = []
        
        # Document header
        filename = doc_data.get('filename', 'Unknown Document')
        story.append(Paragraph(f"📄 {filename}", self.styles['CustomSubtitle']))
        story.append(Spacer(1, 12))
        
        validation = doc_data.get('validation', {})
        found_fields = validation.get('found_fields', {})
        missing_fields = validation.get('missing_fields', {})
        
        # Summary statistics
        total_fields = len(found_fields) + len(missing_fields)
        completion_rate = (len(found_fields) / total_fields * 100) if total_fields > 0 else 0
        
        story.append(Paragraph(f"<b>Summary:</b> {len(found_fields)} found, {len(missing_fields)} missing ({completion_rate:.1f}% complete)", self.styles['Summary']))
        story.append(Spacer(1, 12))
        
        # Found fields section
        if found_fields:
            story.append(Paragraph("✅ <b>Found Fields:</b>", self.styles['SectionHeader']))
            for field_name, field_data in found_fields.items():
                value = field_data.get('value', 'N/A')
                confidence = field_data.get('confidence', 0)
                reasoning = field_data.get('reasoning', '')
                
                field_text = f"<b>{field_name}:</b> {value}"
                if confidence > 0:
                    field_text += f" (Confidence: {confidence*100:.0f}%)"
                if reasoning:
                    field_text += f"<br/><i>Reasoning: {reasoning}</i>"
                
                story.append(Paragraph(field_text, self.styles['FoundField']))
            story.append(Spacer(1, 12))
        
        # Missing fields section
        if missing_fields:
            story.append(Paragraph("❌ <b>Missing Fields:</b>", self.styles['SectionHeader']))
            for field_name, field_data in missing_fields.items():
                question = field_data.get('question', 'No question generated')
                field_text = f"<b>{field_name}</b>"
                if question and question != 'No question generated':
                    field_text += f"<br/><i>Question: {question}</i>"
                
                story.append(Paragraph(field_text, self.styles['MissingField']))
            story.append(Spacer(1, 12))
        
        return story

    def generate_pdf(self, output_path):
        """Generate the PDF report"""
        data = self.load_json_data()
        if not data:
            print("Failed to load JSON data")
            return False
        
        # Create PDF document
        doc = SimpleDocTemplate(output_path, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
        story = []
        
        # Title page
        story.append(Paragraph("Legal Document Validation Report", self.styles['CustomTitle']))
        story.append(Spacer(1, 20))
        story.append(Paragraph(f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", self.styles['Summary']))
        story.append(Spacer(1, 30))
        
        # Executive summary
        story.append(Paragraph("📊 Executive Summary", self.styles['CustomSubtitle']))
        story.append(Spacer(1, 12))
        
        total_docs = len(data)
        total_found = sum(len(doc.get('validation', {}).get('found_fields', {})) for doc in data)
        total_missing = sum(len(doc.get('validation', {}).get('missing_fields', {})) for doc in data)
        overall_completion = (total_found / (total_found + total_missing) * 100) if (total_found + total_missing) > 0 else 0
        
        summary_text = f"""
        <b>Total Documents Processed:</b> {total_docs}<br/>
        <b>Total Fields Found:</b> {total_found}<br/>
        <b>Total Fields Missing:</b> {total_missing}<br/>
        <b>Overall Completion Rate:</b> {overall_completion:.1f}%
        """
        story.append(Paragraph(summary_text, self.styles['Summary']))
        story.append(Spacer(1, 20))
        
        # Summary table
        story.append(Paragraph("📋 Document Summary Table", self.styles['SectionHeader']))
        story.append(Spacer(1, 12))
        
        summary_table = self.create_summary_table(data)
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
        ]))
        story.append(summary_table)
        story.append(Spacer(1, 30))
        
        # Detailed document sections
        story.append(Paragraph("📄 Detailed Document Analysis", self.styles['CustomSubtitle']))
        story.append(Spacer(1, 20))
        
        for i, doc_data in enumerate(data):
            if i > 0:
                story.append(PageBreak())
            
            doc_story = self.create_document_details(doc_data)
            story.extend(doc_story)
        
        # Build PDF
        try:
            doc.build(story)
            print(f"✅ PDF generated successfully: {output_path}")
            return True
        except Exception as e:
            print(f"❌ Error generating PDF: {e}")
            return False

def main():
    """Main function to convert JSON to PDF"""
    # Input and output paths
    json_file = "validation_results/validation_results_all_documents_20250726_204400.json"
    pdf_file = "validation_results/validation_report_20250726_204400.pdf"
    
    # Check if JSON file exists
    if not os.path.exists(json_file):
        print(f"❌ JSON file not found: {json_file}")
        return
    
    # Create converter and generate PDF
    converter = ValidationResultsPDFConverter(json_file)
    success = converter.generate_pdf(pdf_file)
    
    if success:
        print(f"🎉 PDF report generated: {pdf_file}")
        print(f"📁 File location: {os.path.abspath(pdf_file)}")
    else:
        print("❌ Failed to generate PDF report")

if __name__ == "__main__":
    main() 