from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import json
import base64
from datetime import datetime
import google.generativeai as genai
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import pandas as pd
from snc_calculator import SNCCalculator
from image_processor import ImageProcessor

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize SNC Calculator
snc_calc = SNCCalculator()
img_processor = ImageProcessor()

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/api/analyze-image', methods=['POST'])
def analyze_image():
    """Analyze food package image and extract nutrient data"""
    try:
        data = request.json
        image_data = data.get('image')
        
        if not image_data:
            return jsonify({'error': 'No image provided'}), 400
        
        # Save image
        image_path = os.path.join(UPLOAD_FOLDER, f'upload_{datetime.now().timestamp()}.png')
        with open(image_path, 'wb') as f:
            f.write(base64.b64decode(image_data.split(',')[1]))
        
        # Extract data using OCR and AI
        extracted_data = img_processor.process_image(image_path)
        
        return jsonify({
            'success': True,
            'data': extracted_data,
            'image_path': image_path
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/calculate-score', methods=['POST'])
def calculate_score():
    """Calculate SNC score based on nutrient data"""
    try:
        data = request.json
        score_result = snc_calc.calculate_full_score(data)
        
        return jsonify({
            'success': True,
            'result': score_result
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/export-google-sheets', methods=['POST'])
def export_google_sheets():
    """Export data to Google Sheets"""
    try:
        data = request.json
        credentials_path = data.get('credentials_path')
        sheet_name = data.get('sheet_name', 'Pawnut Database')
        
        if not credentials_path:
            return jsonify({'error': 'Google Sheets credentials required'}), 400
        
        # Authenticate
        scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
        creds = ServiceAccountCredentials.from_json_keyfile_name(credentials_path, scope)
        client = gspread.authorize(creds)
        
        # Create or open spreadsheet
        try:
            sheet = client.open(sheet_name).sheet1
        except gspread.SpreadsheetNotFound:
            sheet = client.create(sheet_name).sheet1
        
        # Prepare data
        headers = [
            'Date', 'Product Name', 'Brand', 'SNC Score', 'Rating',
            'Proteins %', 'Lipids %', 'Fibers %', 'Ash %', 'Moisture %',
            'Calcium %', 'Phosphorus %', 'Sodium %', 'Energy kcal/kg',
            'Ingredients', 'Protein Category', 'Splitting Detected',
            'Transformation Score', 'Notes'
        ]
        
        # Check if sheet is empty and add headers
        if not sheet.get_all_values():
            sheet.append_row(headers)
        
        # Add data row
        row = [
            datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            data.get('product_name', ''),
            data.get('brand', ''),
            data.get('snc_score', 0),
            data.get('rating', ''),
            data.get('proteins', ''),
            data.get('lipids', ''),
            data.get('fibers', ''),
            data.get('ash', ''),
            data.get('moisture', ''),
            data.get('calcium', ''),
            data.get('phosphorus', ''),
            data.get('sodium', ''),
            data.get('energy', ''),
            data.get('ingredients', ''),
            data.get('protein_category', ''),
            data.get('splitting_detected', ''),
            data.get('transformation_score', ''),
            data.get('notes', '')
        ]
        sheet.append_row(row)
        
        return jsonify({'success': True, 'message': 'Data exported to Google Sheets'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/export-excel', methods=['POST'])
def export_excel():
    """Export data to Excel file"""
    try:
        data = request.json
        filename = f'pawnut_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        
        # Create DataFrame
        df_data = [{
            'Date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'Product Name': data.get('product_name', ''),
            'Brand': data.get('brand', ''),
            'SNC Score': data.get('snc_score', 0),
            'Rating': data.get('rating', ''),
            'Proteins %': data.get('proteins', ''),
            'Lipids %': data.get('lipids', ''),
            'Fibers %': data.get('fibers', ''),
            'Ash %': data.get('ash', ''),
            'Moisture %': data.get('moisture', ''),
            'Calcium %': data.get('calcium', ''),
            'Phosphorus %': data.get('phosphorus', ''),
            'Sodium %': data.get('sodium', ''),
            'Energy kcal/kg': data.get('energy', ''),
            'Ingredients': data.get('ingredients', ''),
            'Protein Category': data.get('protein_category', ''),
            'Splitting Detected': data.get('splitting_detected', ''),
            'Transformation Score': data.get('transformation_score', ''),
            'Notes': data.get('notes', '')
        }]
        
        df = pd.DataFrame(df_data)
        df.to_excel(filepath, index=False)
        
        return jsonify({
            'success': True,
            'message': 'Excel file created',
            'filename': filename
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download/<filename>', methods=['GET'])
def download_file(filename):
    """Download exported file"""
    return send_from_directory(UPLOAD_FOLDER, filename)

@app.route('/api/export-database', methods=['POST'])
def export_database():
    """Export entire database to Excel file"""
    try:
        data = request.json
        database = data.get('database', [])
        
        if not database:
            return jsonify({'error': 'Database is empty'}), 400
        
        filename = f'pawnut_database_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        
        # Create DataFrame from database
        df_data = []
        for product in database:
            df_data.append({
                'ID': product.get('id', ''),
                'Date': product.get('date', ''),
                'Product Name': product.get('product_name', ''),
                'Brand': product.get('brand', ''),
                'Barcode': product.get('barcode', ''),
                'SNC Score': product.get('snc_score', 0),
                'Rating': product.get('rating', ''),
                'Proteins %': product.get('proteins', ''),
                'Lipids %': product.get('lipids', ''),
                'Fibers %': product.get('fibers', ''),
                'Ash %': product.get('ash', ''),
                'Moisture %': product.get('moisture', ''),
                'Calcium %': product.get('calcium', ''),
                'Phosphorus %': product.get('phosphorus', ''),
                'Sodium %': product.get('sodium', ''),
                'Energy kcal/kg': product.get('energy', ''),
                'Ingredients': product.get('ingredients', ''),
                'Protein Category': product.get('protein_category', ''),
                'Splitting Detected': product.get('splitting_detected', ''),
                'Transformation Score': product.get('transformation_score', ''),
            })
        
        df = pd.DataFrame(df_data)
        df.to_excel(filepath, index=False)
        
        return jsonify({
            'success': True,
            'message': 'Database exported to Excel',
            'filename': filename
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_ENV') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug)
