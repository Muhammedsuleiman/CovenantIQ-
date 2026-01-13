import { useParams, Link, useNavigate } from 'react-router-dom';
import { useQuery, useMutation } from '@tanstack/react-query';
import { ChevronLeft, Plus, TrendingUp, TrendingDown, AlertTriangle, Download } from 'lucide-react';
import api from '../lib/api';
import type { Covenant, CovenantMeasurement, Alert } from '../types';
import Layout from '../components/layout/Layout';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { Card } from '../components/ui/Card';
import { ESGCategoryBadge } from '../components/ui/ESGBadge';
import { AddMeasurementModal } from '../components/covenants/AddMeasurementModal';
import { useState } from 'react';
import { exportToCSV, formatDateForExport, formatNumberForExport, type ExportColumn } from '../lib/export';

export default function CovenantDetail() {
    const { covenantId } = useParams();
    const navigate = useNavigate();
    const [isMeasurementModalOpen, setIsMeasurementModalOpen] = useState(false);

    const { data: covenant, isLoading } = useQuery<Covenant>({
        queryKey: ['covenant', covenantId],
        queryFn: async () => {
            const res = await api.get(`/api/covenants/${covenantId}`);
            return res.data;
        },
    });

    const { data: measurements, refetch: refetchMeasurements } = useQuery<CovenantMeasurement[]>({
        queryKey: ['covenant-measurements', covenantId],
        queryFn: async () => {
            const res = await api.get(`/api/covenants/${covenantId}/measurements`);
            return res.data;
        },
        enabled: !!covenantId,
    });

    const { data: prediction } = useQuery({
        queryKey: ['covenant-prediction', covenantId],
        queryFn: async () => {
            const res = await api.get(`/api/covenants/${covenantId}/prediction`);
            return res.data;
        },
        enabled: !!covenantId && (measurements?.length || 0) >= 3,
    });

    if (isLoading) {
        return <Layout><div className="flex justify-center py-20 text-gray-500">Loading covenant details...</div></Layout>;
    }

    if (!covenant) {
        return <Layout><div className="flex justify-center py-20 text-gray-500">Covenant not found</div></Layout>;
    }

    const getOperatorSymbol = (operator?: string): string => {
        if (!operator) return '';
        const symbols: Record<string, string> = {
            'less_than': '<',
            'greater_than': '>',
            'less_or_equal': '≤',
            'greater_or_equal': '≥',
            'equal': '='
        };
        return symbols[operator] || operator;
    };

    const getStatusColor = (status: string) => {
        switch (status) {
            case 'compliant': return 'text-status-success';
            case 'warning': return 'text-status-warning';
            case 'breach': return 'text-status-danger';
            default: return 'text-gray-600';
        }
    };

    const handleExportMeasurements = () => {
        if (!measurements || measurements.length === 0) return;

        const columns: ExportColumn[] = [
            {
                key: 'measurement_date',
                label: 'Date',
                format: (value) => formatDateForExport(value)
            },
            {
                key: 'actual_value',
                label: 'Actual Value',
                format: (value) => formatNumberForExport(value)
            },
            {
                key: 'threshold_value',
                label: 'Threshold',
                format: (value) => formatNumberForExport(value)
            },
            {
                key: 'distance_to_breach',
                label: 'Distance to Breach',
                format: (value) => formatNumberForExport(value)
            },
            { key: 'status', label: 'Status' },
            { key: 'notes', label: 'Notes' }
        ];

        const timestamp = new Date().toISOString().split('T')[0];
        const covenantName = covenant?.covenant_name.replace(/\s+/g, '_').toLowerCase() || 'covenant';
        const filename = `${covenantName}_measurements_${timestamp}.csv`;

        exportToCSV(measurements, columns, filename);
    };

    return (
        <Layout
            title={covenant.covenant_name}
            actions={
                <div className="flex gap-3">
                    <Button
                        variant="secondary"
                        size="sm"
                        onClick={handleExportMeasurements}
                        disabled={!measurements || measurements.length === 0}
                    >
                        <Download className="w-4 h-4 mr-2" />
                        Export
                    </Button>
                    <Button
                        variant="primary"
                        size="sm"
                        onClick={() => setIsMeasurementModalOpen(true)}
                    >
                        <Plus className="w-4 h-4 mr-2" />
                        Add Measurement
                    </Button>
                </div>
            }
        >
            <Link
                to={`/loans/${covenant.loan_agreement_id}`}
                className="inline-flex items-center text-sm text-gray-500 hover:text-black mb-6"
            >
                <ChevronLeft className="w-4 h-4 mr-1" /> Back to Loan
            </Link>

            {/* Covenant Overview */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
                <Card>
                    <span className="text-xs uppercase tracking-widest text-gray-500 font-medium">Type</span>
                    <div className="mt-2 flex items-center gap-2">
                        <span className="text-sm font-semibold text-black capitalize">{covenant.covenant_type}</span>
                        {covenant.esg_category && <ESGCategoryBadge category={covenant.esg_category} />}
                    </div>
                </Card>

                <Card>
                    <span className="text-xs uppercase tracking-widest text-gray-500 font-medium">Threshold</span>
                    <div className="text-lg font-bold text-black mt-1 font-tabular">
                        {getOperatorSymbol(covenant.threshold_operator)} {covenant.threshold_value}
                    </div>
                </Card>

                <Card>
                    <span className="text-xs uppercase tracking-widest text-gray-500 font-medium">Latest Value</span>
                    <div className="text-lg font-bold text-black mt-1 font-tabular">
                        {covenant.latest_value?.toFixed(2) || 'N/A'}
                    </div>
                </Card>

                <Card>
                    <span className="text-xs uppercase tracking-widest text-gray-500 font-medium">Status</span>
                    <div className="mt-2">
                        <Badge variant={
                            covenant.latest_status === 'compliant' ? 'success' :
                                covenant.latest_status === 'warning' ? 'warning' :
                                    covenant.latest_status === 'breach' ? 'danger' : 'neutral'
                        }>
                            {covenant.latest_status?.toUpperCase() || 'PENDING'}
                        </Badge>
                    </div>
                </Card>
            </div>

            {/* Description */}
            {covenant.description && (
                <Card className="mb-8">
                    <h3 className="text-sm font-semibold text-black mb-2">Description</h3>
                    <p className="text-sm text-gray-600 leading-relaxed">{covenant.description}</p>
                </Card>
            )}

            {/* Prediction Alert */}
            {prediction?.prediction && (
                <Card className="mb-8 bg-status-warning-bg border-status-warning-border">
                    <div className="flex gap-3">
                        <AlertTriangle className="w-5 h-5 text-status-warning shrink-0 mt-0.5" />
                        <div className="flex-1">
                            <h3 className="text-sm font-semibold text-black mb-1">Breach Predicted</h3>
                            <p className="text-sm text-gray-700 mb-2">
                                Based on current trends, this covenant is predicted to breach in{' '}
                                <strong>{prediction.prediction.days_until_breach} days</strong>{' '}
                                (on {new Date(prediction.prediction.predicted_breach_date).toLocaleDateString()}).
                            </p>
                            <div className="flex items-center gap-4 text-xs text-gray-600">
                                <span>Confidence: <strong>{Math.round(prediction.prediction.confidence * 100)}%</strong></span>
                                <span>•</span>
                                <span>Trajectory: <strong className="capitalize">{prediction.prediction.current_trajectory}</strong></span>
                                <span>•</span>
                                <span>Predicted Value: <strong>{prediction.prediction.predicted_value_at_breach?.toFixed(2)}</strong></span>
                            </div>
                        </div>
                    </div>
                </Card>
            )}

            {/* Measurement History */}
            <Card>
                <div className="flex justify-between items-center mb-4">
                    <h3 className="text-lg font-semibold text-black">Measurement History</h3>
                    <span className="text-sm text-gray-500">
                        {measurements?.length || 0} measurements
                    </span>
                </div>

                {!measurements || measurements.length === 0 ? (
                    <div className="text-center py-12 text-gray-500 bg-gray-50 rounded-lg border border-dashed border-gray-300">
                        <p className="mb-3">No measurements recorded yet.</p>
                        <Button
                            variant="secondary"
                            size="sm"
                            onClick={() => setIsMeasurementModalOpen(true)}
                        >
                            <Plus className="w-4 h-4 mr-2" />
                            Add First Measurement
                        </Button>
                    </div>
                ) : (
                    <div className="overflow-x-auto">
                        <table className="w-full">
                            <thead>
                                <tr className="border-b border-gray-200">
                                    <th className="text-left text-xs font-semibold text-gray-600 uppercase tracking-wider py-3 px-4">
                                        Date
                                    </th>
                                    <th className="text-right text-xs font-semibold text-gray-600 uppercase tracking-wider py-3 px-4">
                                        Actual Value
                                    </th>
                                    <th className="text-right text-xs font-semibold text-gray-600 uppercase tracking-wider py-3 px-4">
                                        Threshold
                                    </th>
                                    <th className="text-right text-xs font-semibold text-gray-600 uppercase tracking-wider py-3 px-4">
                                        Distance
                                    </th>
                                    <th className="text-center text-xs font-semibold text-gray-600 uppercase tracking-wider py-3 px-4">
                                        Status
                                    </th>
                                    <th className="text-left text-xs font-semibold text-gray-600 uppercase tracking-wider py-3 px-4">
                                        Notes
                                    </th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-gray-100">
                                {measurements.map((measurement, index) => {
                                    const prevMeasurement = index < measurements.length - 1 ? measurements[index + 1] : null;
                                    const change = prevMeasurement
                                        ? measurement.actual_value - prevMeasurement.actual_value
                                        : null;

                                    return (
                                        <tr key={measurement.id} className="hover:bg-gray-50 transition-colors">
                                            <td className="py-3 px-4 text-sm text-gray-900">
                                                {new Date(measurement.measurement_date).toLocaleDateString('en-US', {
                                                    year: 'numeric',
                                                    month: 'short',
                                                    day: 'numeric'
                                                })}
                                            </td>
                                            <td className="py-3 px-4 text-right">
                                                <div className="flex items-center justify-end gap-2">
                                                    <span className="text-sm font-semibold text-black font-tabular">
                                                        {measurement.actual_value?.toFixed(2)}
                                                    </span>
                                                    {change !== null && (
                                                        <span className={`text-xs flex items-center gap-0.5 ${change > 0 ? 'text-red-600' : change < 0 ? 'text-green-600' : 'text-gray-400'}`}>
                                                            {change > 0 ? (
                                                                <><TrendingUp className="w-3 h-3" /> +{change.toFixed(2)}</>
                                                            ) : change < 0 ? (
                                                                <><TrendingDown className="w-3 h-3" /> {change.toFixed(2)}</>
                                                            ) : (
                                                                <>—</>
                                                            )}
                                                        </span>
                                                    )}
                                                </div>
                                            </td>
                                            <td className="py-3 px-4 text-right text-sm text-gray-600 font-tabular">
                                                {measurement.threshold_value?.toFixed(2) || 'N/A'}
                                            </td>
                                            <td className="py-3 px-4 text-right">
                                                <span className={`text-sm font-medium font-tabular ${
                                                    (measurement.distance_to_breach || 0) < 0 ? 'text-status-danger' :
                                                    (measurement.distance_to_breach || 0) < (measurement.threshold_value || 0) * 0.1 ? 'text-status-warning' :
                                                    'text-status-success'
                                                }`}>
                                                    {measurement.distance_to_breach?.toFixed(2) || 'N/A'}
                                                </span>
                                            </td>
                                            <td className="py-3 px-4 text-center">
                                                <Badge
                                                    variant={
                                                        measurement.status === 'compliant' ? 'success' :
                                                        measurement.status === 'warning' ? 'warning' :
                                                        measurement.status === 'breach' ? 'danger' : 'neutral'
                                                    }
                                                    size="sm"
                                                >
                                                    {measurement.status.toUpperCase()}
                                                </Badge>
                                            </td>
                                            <td className="py-3 px-4 text-sm text-gray-600 max-w-xs truncate">
                                                {measurement.notes || '—'}
                                            </td>
                                        </tr>
                                    );
                                })}
                            </tbody>
                        </table>
                    </div>
                )}
            </Card>

            {/* Add Measurement Modal */}
            <AddMeasurementModal
                isOpen={isMeasurementModalOpen}
                onClose={() => setIsMeasurementModalOpen(false)}
                onSuccess={() => {
                    refetchMeasurements();
                }}
                covenantId={covenant.id}
                covenantName={covenant.covenant_name}
                thresholdValue={covenant.threshold_value}
                thresholdOperator={covenant.threshold_operator}
            />
        </Layout>
    );
}
