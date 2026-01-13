import { useQuery, useMutation } from '@tanstack/react-query';
import { AlertTriangle, CheckCircle, Check, X } from 'lucide-react';
import api from '../lib/api';
import type { Alert } from '../types';
import Layout from '../components/layout/Layout';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import { formatRelativeTime } from '../lib/utils';
// import { getSeverityColor } from '../lib/dashboard-utils';

export default function Alerts() {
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

    return (
        <Layout title="Alerts">
            <div className="space-y-6 max-w-4xl mx-auto">
                {isLoading ? (
                    <div className="text-center py-12 text-gray-500">Loading alerts...</div>
                ) : alerts && alerts.length > 0 ? (
                    alerts.map((alert) => (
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
                ) : (
                    <div className="text-center py-12">
                        <div className="mx-auto w-12 h-12 bg-gray-100 rounded-full flex items-center justify-center mb-3">
                            <CheckCircle className="w-6 h-6 text-status-success" />
                        </div>
                        <h3 className="text-lg font-semibold text-black mb-1">All Clear</h3>
                        <p className="text-gray-500">You have no active alerts.</p>
                    </div>
                )}
            </div>
        </Layout>
    );
}
