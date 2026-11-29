import csv
from datetime import datetime, timedelta
import json
import urllib.request
import boto3

start_date = datetime(2022, 1, 1)
end_date = datetime(2022, 12, 31)
current_date = start_date
records = []

while current_date <= end_date:
  d_str = current_date.strftime('%Y%m%d')
  url = f'https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?date={d_str}&json'
  try:
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as resp:
      data = json.loads(resp.read().decode('utf-8'))
      row = {
          'Date': current_date.strftime('%Y-%m-%d'),
          'USD': None,
          'EUR': None,
      }
      for item in data:
        if item.get('cc') == 'USD':
          row['USD'] = item.get('rate')
        elif item.get('cc') == 'EUR':
          row['EUR'] = item.get('rate')
      if row['USD'] and row['EUR']:
        records.append(row)
  except Exception:
    pass
  current_date += timedelta(days=3)

csv_filename = 'nbu_rates_2022.csv'
with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
  writer = csv.DictWriter(f, fieldnames=['Date', 'USD', 'EUR'])
  writer.writeheader()
  writer.writerows(records)

s3 = boto3.client('s3', region_name='eu-north-1')
s3.upload_file(csv_filename, 'derevianko-lab2-bucket', csv_filename)
print('Успішно завантажено на S3!')
