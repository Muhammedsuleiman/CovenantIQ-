import { useState, useMemo } from 'react';
import { useQuery, useMutation } from '@tanstack/react-query';
import { AlertTriangle, CheckCircle, Check, X, Filter, Download } from 'lucide-react';
import api from '../lib/api';
import type { Alert } from '../types';
import Layout from '../components/layout/Layout';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import { formatRelativeTime } from '../lib/utils';
import { exportToCSV, formatDateForExport, type ExportColumn } from '../lib/export';
// import { getSeverityColor } from '../lib/dashboard-utils';

export default function Alerts() {
    const [showFilters, setShowFilters] = useState(false);
    const [severityFilter, setSeverityFilter] = useState<string[]>([]);
    const [typeFilter, setTypeFilter] = useState<string[]>([]);
    const [statusFilter, setStatusFilter] = useState<string>('all'); // 'all', 'unread', 'read', 'unresolved', 'resolved'

    const { data: alerts, isLoading, refetch } = useQuery<Alert[]>({
        queryKey: ['alerts'],
        queryFn: async () => {
            const res = await api.get('/api/alerts/');
            return res.data;
        },
    });

    const resolveAlertMutation = useMutation({
        mutationFn: async (alertId: string) => {
            await api.put(`/api/alerts/${alertId}/resolve`);
        },
        onSuccess: () => {
            refetch();
        },
    });

    const markAsReadMutation = useMutation({
        mutationFn: async (alertId: string) => {
            await api.put(`/api/alerts/${alertId}/read`);
        },
        onSuccess: () => {
            refetch();
        },
    });

    // Filter logic
    const filteredAlerts = useMemo(() => {
        if (!alerts) return [];

        return alerts.filter(alert => {
            // Severity filter
            if (severityFilter.length > 0 && !severityFilter.includes(alert.severity)) {
                return false;
            }

            // Type filter
            if (typeFilter.length > 0 && !typeFilter.includes(alert.alert_type)) {
                return false;
            }

            // Status filter
            if (statusFilter === 'unread' && alert.is_read) return false;
            if (statusFilter === 'read' && !alert.is_read) return false;
            if (statusFilter === 'unresolved' && alert.is_resolved) return false;
            if (statusFilter === 'resolved' && !alert.is_resolved) return false;

            return true;
        });
    }, [alerts, severityFilter, typeFilter, statusFilter]);

    const toggleSeverityFilter = (severity: string) => {
        setSeverityFilter(prev =>
            prev.includes(severity)
                ? prev.filter(s => s !== severity)
                : [...prev, severity]
        );
    };

    const toggleTypeFilter = (type: string) => {
        setTypeFilter(prev =>
            prev.includes(type)
                ? prev.filter(t => t !== type)
                : [...prev, type]
        );
    };

    const clearFilters = () => {
        setSeverityFilter([]);
        setTypeFilter([]);
        setStatusFilter('all');
    };

    const hasActiveFilters = severityFilter.length > 0 || typeFilter.length > 0 || statusFilter !== 'all';

    const handleExport = () => {
        if (!filteredAlerts || filteredAlerts.length === 0) return;

        const columns: ExportColumn[] = [
            { key: 'title', label: 'Title' },
            { key: 'message', label: 'Message' },
            { key: 'severity', label: 'Severity' },
            { key: 'alert_type', label: 'Alert Type' },
            {
                key: 'created_at',
                label: 'Created Date',
                format: (value) => formatDateForExport(value)
            },
            {
                key: 'predicted_breach_date',
                label: 'Predicted Breach Date',
                format: (value) => formatDateForExport(value)
            },
            {
                key: 'is_read',
                label: 'Read',
                format: (value) => value ? 'Yes' : 'No'
            },
            {
                key: 'is_resolved',
                label: 'Resolved',
                format: (value) => value ? 'Yes' : 'No'
            }
        ];

        const timestamp = new Date().toISOString().split('T')[0];
        const filename = `alerts_export_${timestamp}.csv`;

        exportToCSV(filteredAlerts, columns, filename);
    };

    return (
        <Layout
            title="Alerts"
            actions={
                <div className="flex gap-3">
                    <Button
                        variant="secondary"
                        size="sm"
                        onClick={handleExport}
                        disabled={!filteredAlerts || filteredAlerts.length === 0}
                    >
                        <Download className="w-4 h-4 mr-2" />
                        Export
                    </Button>
                    <Button
                        variant={showFilters || hasActiveFilters ? "primary" : "secondary"}
                        size="sm"
                        onClick={() => setShowFilters(!showFilters)}
                    >
                        <Filter className="w-4 h-4 mr-2" />
                        Filter {hasActiveFilters && `(${severityFilter.length + typeFilter.length + (statusFilter !== 'all' ? 1 : 0)})`}
                    </Button>
                </div>
            }
        >
            <div className="space-y-6 max-w-4xl mx-auto">
                {/* Filter Panel */}
                {showFilters && (
                    <div className="p-4 bg-white border border-gray-200 rounded-lg space-y-4">
                        <div className="flex items-center justify-between">
                            <h3 className="text-sm font-semibold text-black">Filters</h3>
                            {hasActiveFilters && (
                                <button
                                    onClick={clearFilters}
                                    className="text-xs text-gray-500 hover:text-black"
                                >
                                    Clear all
                                </button>
                            )}
                        </div>

                        {/* Severity Filter */}
                        <div>
                            <label className="block text-xs font-medium text-gray-700 mb-2">Severity</label>
                            <div className="flex flex-wrap gap-2">
                                {['critical', 'high', 'medium'].map(severity => (
                                    <button
                                        key={severity}
                                        onClick={() => toggleSeverityFilter(severity)}
                                        className={`px-3 py-1.5 text-xs rounded-full border transition-colors ${
                                            severityFilter.includes(severity)
                                                ? 'bg-black text-white border-black'
                                                : 'bg-white text-gray-700 border-gray-200 hover:border-gray-300'
                                        }`}
                                    >
                                        {severity.charAt(0).toUpperCase() + severity.slice(1)}
                                    </button>
                                ))}
                            </div>
                        </div>

                        {/* Type Filter */}
                        <div>
                            <label className="block text-xs font-medium text-gray-700 mb-2">Alert Type</label>
                            <div className="flex flex-wrap gap-2">
                                {['breach', 'prediction'].map(type => (
                                    <button
                                        key={type}
                                        onClick={() => toggleTypeFilter(type)}
                                        className={`px-3 py-1.5 text-xs rounded-full border transition-colors ${
                                            typeFilter.includes(type)
                                                ? 'bg-black text-white border-black'
                                                : 'bg-white text-gray-700 border-gray-200 hover:border-gray-300'
                                        }`}
                                    >
                                        {type.charAt(0).toUpperCase() + type.slice(1)}
                                    </button>
                                ))}
                            </div>
                        </div>

                        {/* Status Filter */}
                        <div>
                            <label className="block text-xs font-medium text-gray-700 mb-2">Status</label>
                            <div className="flex flex-wrap gap-2">
                                {[
                                    { value: 'all', label: 'All' },
                                    { value: 'unread', label: 'Unread' },
                                    { value: 'read', label: 'Read' },
                                    { value: 'unresolved', label: 'Unresolved' },
                                    { value: 'resolved', label: 'Resolved' }
                                ].map(option => (
                                    <button
                                        key={option.value}
                                        onClick={() => setStatusFilter(option.value)}
                                        className={`px-3 py-1.5 text-xs rounded-full border transition-colors ${
                                            statusFilter === option.value
                                                ? 'bg-black text-white border-black'
                                                : 'bg-white text-gray-700 border-gray-200 hover:border-gray-300'
                                        }`}
                                    >
                                        {option.label}
                                    </button>
                                ))}
                            </div>
                        </div>
                    </div>
                )}

                {/* Results count */}
                {alerts && alerts.length > 0 && (
                    <div className="text-xs text-gray-600">
                        Showing <span className="font-semibold text-black">{filteredAlerts.length}</span> of{' '}
                        <span className="font-semibold text-black">{alerts.length}</span> alerts
                    </div>
                )}
                {isLoading ? (
                    <div className="text-center py-12 text-gray-500">Loading alerts...</div>
                ) : !alerts || alerts.length === 0 ? (
                    <div className="text-center py-12">
                        <div className="mx-auto w-12 h-12 bg-gray-100 rounded-full flex items-center justify-center mb-3">
                            <CheckCircle className="w-6 h-6 text-status-success" />
                        </div>
                        <h3 className="text-lg font-semibold text-black mb-1">All Clear</h3>
                        <p className="text-gray-500">You have no active alerts.</p>
                    </div>
                ) : filteredAlerts.length === 0 ? (
                    <div className="text-center py-12">
                        <p className="text-gray-500 text-sm mb-2">No alerts match your filters</p>
                        <button
                            onClick={clearFilters}
                            className="text-xs text-black hover:underline"
                        >
                            Clear filters
                        </button>
                    </div>
                ) : (
                    filteredAlerts.map((alert) => (
                        <Card key={alert.id} className="flex gap-4 p-5 hover:border-black transition-colors cursor-pointer">
                            <div className={`mt-1 p-2 rounded-full shrink-0 ${alert.severity === 'high' ? 'bg-status-danger-bg text-status-danger' :
                                alert.severity === 'medium' ? 'bg-status-warning-bg text-status-warning' :
                                    'bg-status-info-bg text-status-info'
                                }`}>
                                <AlertTriangle className="w-5 h-5" />
                            </div>

                            <div className="flex-1 min-w-0">
                                <div className="flex justify-between items-start mb-1">
                                    <h3 className="font-semibold text-black">{alert.title}</h3>
                                    <span className="text-xs text-gray-500 whitespace-nowrap ml-4">
                                        {formatRelativeTime(alert.created_at)}
                                    </span>
                                </div>
                                <p className="text-sm text-gray-600 mb-3 leading-relaxed">
                                    {alert.message}
                                </p>

                                <div className="flex items-center justify-between gap-2">
                                    <div className="flex items-center gap-2">
                                        <Badge variant={
                                            alert.severity === 'critical' ? 'danger' :
                                                alert.severity === 'high' ? 'danger' :
                                                    alert.severity === 'medium' ? 'warning' : 'info'
                                        }>
                                            {alert.severity.toUpperCase()}
                                        </Badge>
                                        <span className="text-xs text-gray-400">•</span>
                                        <span className="text-xs text-gray-500">
                                            {alert.alert_type === 'prediction' && alert.predicted_breach_date
                                                ? `Predicted breach: ${new Date(alert.predicted_breach_date).toLocaleDateString()}`
                                                : alert.alert_type === 'breach'
                                                    ? 'Active breach'
                                                    : 'Alert'
                                            }
                                        </span>
                                    </div>
                                    <div className="flex gap-2">
                                        {!alert.is_read && (
                                            <Button
                                                variant="secondary"
                                                size="sm"
                                                onClick={() => markAsReadMutation.mutate(alert.id)}
                                            >
                                                <Check className="w-4 h-4" />
                                                Mark Read
                                            </Button>
                                        )}
                                        <Button
                                            variant="secondary"
                                            size="sm"
                                            onClick={() => resolveAlertMutation.mutate(alert.id)}
                                        >
                                            <X className="w-4 h-4" />
                                            Resolve
                                        </Button>
                                    </div>
                                </div>
                            </div>
                        </Card>
                    ))
                )}
            </div>
        </Layout>
    );
}
