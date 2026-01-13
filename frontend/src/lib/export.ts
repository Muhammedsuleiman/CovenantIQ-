/**
 * Export utility functions for generating CSV/Excel files
 */

export interface ExportColumn {
    key: string;
    label: string;
    format?: (value: any) => string;
}

/**
 * Convert array of objects to CSV string
 */
export function convertToCSV<T>(
    data: T[],
    columns: ExportColumn[]
): string {
    if (!data || data.length === 0) {
        return '';
    }

    // Header row
    const headers = columns.map(col => `"${col.label}"`).join(',');

    // Data rows
    const rows = data.map(item => {
        return columns.map(col => {
            const value = (item as any)[col.key];
            const formatted = col.format ? col.format(value) : value;
            // Escape quotes and wrap in quotes
            const escaped = formatted !== null && formatted !== undefined
                ? String(formatted).replace(/"/g, '""')
                : '';
            return `"${escaped}"`;
        }).join(',');
    });

    return [headers, ...rows].join('\n');
}

/**
 * Download CSV file
 */
export function downloadCSV(content: string, filename: string) {
    const blob = new Blob([content], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);

    link.setAttribute('href', url);
    link.setAttribute('download', filename);
    link.style.visibility = 'hidden';

    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);

    URL.revokeObjectURL(url);
}

/**
 * Export data to CSV file
 */
export function exportToCSV<T>(
    data: T[],
    columns: ExportColumn[],
    filename: string
) {
    const csv = convertToCSV(data, columns);
    downloadCSV(csv, filename);
}

/**
 * Format date for export
 */
export function formatDateForExport(date: string | Date | null | undefined): string {
    if (!date) return '';
    const d = typeof date === 'string' ? new Date(date) : date;
    return d.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

/**
 * Format currency for export
 */
export function formatCurrencyForExport(amount: number | null | undefined, currency: string = '€'): string {
    if (amount === null || amount === undefined) return '';
    return `${currency}${amount.toLocaleString()}`;
}

/**
 * Format number for export
 */
export function formatNumberForExport(num: number | null | undefined, decimals: number = 2): string {
    if (num === null || num === undefined) return '';
    return num.toFixed(decimals);
}
