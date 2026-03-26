"""Analytics module for CSV processing and earnings tracking."""
import csv
import io
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from core.db import query_all, query_one, execute


def parse_csv_upload(file_content: bytes, platform: str = "onlyfans") -> List[Dict[str, Any]]:
    """
    Parse uploaded CSV from creator platforms.
    Returns list of earnings records ready for DB insertion.
    """
    # Decode bytes to string
    content = file_content.decode('utf-8-sig')  # Handle BOM if present
    reader = csv.DictReader(io.StringIO(content))
    
    records = []
    for row in reader:
        # Basic OnlyFans CSV format (adjust based on actual format)
        # Expected columns: Date, Subscriptions, Tips, PPV, Total
        try:
            record = {
                'date': _parse_date(row.get('Date', row.get('date', ''))),
                'platform': platform,
                'subs_revenue': _parse_cents(row.get('Subscriptions', row.get('subs', '0'))),
                'tips_revenue': _parse_cents(row.get('Tips', row.get('tips', '0'))),
                'ppv_revenue': _parse_cents(row.get('PPV', row.get('ppv', '0'))),
                'other_revenue': _parse_cents(row.get('Other', '0')),
                'new_subs': int(row.get('New Subs', row.get('new_subs', '0')) or 0),
                'total_subs': int(row.get('Total Subs', row.get('total_subs', '0')) or 0),
                'churned_subs': int(row.get('Churned', row.get('churned', '0')) or 0),
            }
            if record['date']:  # Only add if we have a valid date
                records.append(record)
        except Exception as e:
            # Skip malformed rows
            print(f"Skipping row due to error: {e}")
            continue
    
    return records


def _parse_date(date_str: str) -> Optional[str]:
    """Parse date string into YYYY-MM-DD format."""
    if not date_str:
        return None
    
    # Try common date formats
    formats = ['%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y', '%Y/%m/%d']
    for fmt in formats:
        try:
            dt = datetime.strptime(date_str.strip(), fmt)
            return dt.strftime('%Y-%m-%d')
        except ValueError:
            continue
    return None


def _parse_cents(value: str) -> int:
    """Convert dollar string to integer cents."""
    if not value:
        return 0
    # Remove currency symbols and commas
    cleaned = value.replace('$', '').replace(',', '').strip()
    try:
        return int(float(cleaned) * 100)
    except ValueError:
        return 0


def import_earnings(user_id: int, records: List[Dict[str, Any]]) -> int:
    """
    Import earnings records into database.
    Returns count of records inserted.
    """
    count = 0
    for record in records:
        try:
            # Use INSERT OR REPLACE to handle duplicate dates
            execute("""
                INSERT OR REPLACE INTO earnings 
                (user_id, date, platform, subs_revenue, tips_revenue, ppv_revenue, 
                 other_revenue, new_subs, total_subs, churned_subs)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, [
                user_id,
                record['date'],
                record['platform'],
                record['subs_revenue'],
                record['tips_revenue'],
                record['ppv_revenue'],
                record['other_revenue'],
                record['new_subs'],
                record['total_subs'],
                record['churned_subs']
            ])
            count += 1
        except Exception as e:
            print(f"Error inserting record: {e}")
            continue
    
    return count


def get_earnings_summary(user_id: int, days: int = 30) -> Dict[str, Any]:
    """
    Get earnings summary for last N days.
    Returns aggregated metrics and KPIs.
    """
    # Handle "all time" - use earliest possible date instead of huge timedelta
    if days >= 365000:  # All time
        cutoff_date = '1900-01-01'
    else:
        cutoff_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    
    # Get total revenues
    totals = query_one("""
        SELECT 
            SUM(subs_revenue) as total_subs,
            SUM(tips_revenue) as total_tips,
            SUM(ppv_revenue) as total_ppv,
            SUM(other_revenue) as total_other,
            COUNT(*) as days_count
        FROM earnings
        WHERE user_id = ? AND date >= ?
    """, [user_id, cutoff_date]) or {}
    
    # Get current subscriber count (most recent)
    current_subs = query_one("""
        SELECT total_subs, new_subs, churned_subs, date
        FROM earnings
        WHERE user_id = ?
        ORDER BY date DESC
        LIMIT 1
    """, [user_id]) or {}
    
    # Calculate deltas (compare to previous period)
    prev_cutoff = (datetime.now() - timedelta(days=days*2)).strftime('%Y-%m-%d')
    prev_totals = query_one("""
        SELECT 
            SUM(subs_revenue) as total_subs,
            SUM(tips_revenue) as total_tips,
            SUM(ppv_revenue) as total_ppv
        FROM earnings
        WHERE user_id = ? AND date >= ? AND date < ?
    """, [user_id, prev_cutoff, cutoff_date]) or {}
    
    # Calculate percentage changes
    def calc_delta(current, previous):
        if not previous or previous == 0:
            return 0
        return round(((current - previous) / previous) * 100, 1)
    
    total_revenue = (totals.get('total_subs', 0) or 0) + \
                   (totals.get('total_tips', 0) or 0) + \
                   (totals.get('total_ppv', 0) or 0) + \
                   (totals.get('total_other', 0) or 0)
    
    prev_revenue = (prev_totals.get('total_subs', 0) or 0) + \
                   (prev_totals.get('total_tips', 0) or 0) + \
                   (prev_totals.get('total_ppv', 0) or 0)
    
    return {
        'period_days': days,
        'total_revenue': total_revenue,
        'subs_revenue': totals.get('total_subs', 0) or 0,
        'tips_revenue': totals.get('total_tips', 0) or 0,
        'ppv_revenue': totals.get('total_ppv', 0) or 0,
        'other_revenue': totals.get('total_other', 0) or 0,
        'current_subs': current_subs.get('total_subs', 0) or 0,
        'new_subs': current_subs.get('new_subs', 0) or 0,
        'churned_subs': current_subs.get('churned_subs', 0) or 0,
        'revenue_delta_pct': calc_delta(total_revenue, prev_revenue),
        'days_with_data': totals.get('days_count', 0) or 0,
        'last_update': current_subs.get('date', 'N/A'),
    }


def get_earnings_by_date(user_id: int, limit: int = 30) -> List[Dict[str, Any]]:
    """Get earnings records ordered by date (most recent first)."""
    return query_all("""
        SELECT 
            date,
            platform,
            subs_revenue,
            tips_revenue,
            ppv_revenue,
            other_revenue,
            (subs_revenue + tips_revenue + ppv_revenue + other_revenue) as total,
            total_subs,
            new_subs,
            churned_subs
        FROM earnings
        WHERE user_id = ?
        ORDER BY date DESC
        LIMIT ?
    """, [user_id, limit])


def format_cents(cents: int) -> str:
    """Format integer cents as dollar string."""
    if cents is None:
        return "$0.00"
    dollars = cents / 100
    return f"${dollars:,.2f}"


def export_earnings_csv(user_id: int, days: int = 30) -> str:
    """
    Generate CSV export of earnings data.
    Returns CSV string ready for download.
    """
    # Handle "all time" - use earliest possible date instead of huge timedelta
    if days >= 365000:  # All time
        cutoff_date = '1900-01-01'
    else:
        cutoff_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    
    data = query_all("""
        SELECT 
            date,
            platform,
            subs_revenue,
            tips_revenue,
            ppv_revenue,
            other_revenue,
            (subs_revenue + tips_revenue + ppv_revenue + other_revenue) as total_revenue,
            new_subs,
            total_subs,
            churned_subs
        FROM earnings
        WHERE user_id = ? AND date >= ?
        ORDER BY date DESC
    """, [user_id, cutoff_date])
    
    if not data:
        return "Date,Platform,Subscriptions,Tips,PPV,Other,Total,New Subs,Total Subs,Churned\n"
    
    # Build CSV
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Header
    writer.writerow([
        'Date', 'Platform', 'Subscriptions', 'Tips', 'PPV', 
        'Other', 'Total', 'New Subs', 'Total Subs', 'Churned'
    ])
    
    # Data rows
    for row in data:
        writer.writerow([
            row['date'],
            row['platform'],
            f"${row['subs_revenue'] / 100:.2f}",
            f"${row['tips_revenue'] / 100:.2f}",
            f"${row['ppv_revenue'] / 100:.2f}",
            f"${row['other_revenue'] / 100:.2f}",
            f"${row['total_revenue'] / 100:.2f}",
            row['new_subs'],
            row['total_subs'],
            row['churned_subs']
        ])
    
    return output.getvalue()


def get_chart_data(user_id: int, days: int = 30) -> Dict[str, Any]:
    """
    Get data formatted for Plotly charts.
    Returns revenue trend, breakdown, and subscriber data.
    """
    # Handle "all time" - use earliest possible date instead of huge timedelta
    if days >= 365000:  # All time
        cutoff_date = '1900-01-01'
    else:
        cutoff_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    
    # Get daily data for trends
    daily_data = query_all("""
        SELECT 
            date,
            subs_revenue,
            tips_revenue,
            ppv_revenue,
            (subs_revenue + tips_revenue + ppv_revenue + other_revenue) as total,
            total_subs,
            new_subs,
            churned_subs
        FROM earnings
        WHERE user_id = ? AND date >= ?
        ORDER BY date ASC
    """, [user_id, cutoff_date])
    
    if not daily_data:
        return {
            'dates': [],
            'revenue': [],
            'subs_revenue': [],
            'tips_revenue': [],
            'ppv_revenue': [],
            'total_subs': [],
            'new_subs': [],
            'churned_subs': []
        }
    
    return {
        'dates': [d['date'] for d in daily_data],
        'revenue': [d['total'] / 100 for d in daily_data],
        'subs_revenue': [d['subs_revenue'] / 100 for d in daily_data],
        'tips_revenue': [d['tips_revenue'] / 100 for d in daily_data],
        'ppv_revenue': [d['ppv_revenue'] / 100 for d in daily_data],
        'total_subs': [d['total_subs'] for d in daily_data],
        'new_subs': [d['new_subs'] for d in daily_data],
        'churned_subs': [d['churned_subs'] for d in daily_data]
    }
