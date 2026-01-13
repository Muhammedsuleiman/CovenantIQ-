import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { format } from 'date-fns';
import { Plus } from 'lucide-react';
import api from '../../lib/api';
import type { BorrowerFinancial } from '../../types';
import { Button } from '../ui/Button';
import { AddFinancialModal } from './AddFinancialModal';

interface FinancialsTabProps {
    loanId: string;
}

export function FinancialsTab({ loanId }: FinancialsTabProps) {
    const [isModalOpen, setIsModalOpen] = useState(false);

    const { data: financials, isLoading, refetch } = useQuery<BorrowerFinancial[]>({
        queryKey: ['loan-financials', loanId],
        queryFn: async () => {
            const res = await api.get(`/api/loans/${loanId}/financials`);
            return res.data;
        },
        enabled: !!loanId,
    });

    const formatCurrency = (value: number | null) => {
        if (value === null) return 'N/A';
        return `€${value.toLocaleString()}`;
    };

    const calculateRatio = (numerator: number | null, denominator: number | null) => {
        if (!numerator || !denominator || denominator === 0) return 'N/A';
        return (numerator / denominator).toFixed(2);
    };

    if (isLoading) {
        return (
            <div className="flex justify-center py-12">
                <div className="text-gray-500">Loading financial data...</div>
            </div>
        );
    }

    if (!financials || financials.length === 0) {
        return (
            <>
                <div className="text-center py-12 bg-gray-50 rounded-lg border border-dashed border-gray-300">
                    <p className="text-gray-500 mb-3">No financial data available</p>
                    <p className="text-xs text-gray-400 mb-4">Financial metrics will appear here once uploaded</p>
                    <Button
                        variant="primary"
                        size="sm"
                        onClick={() => setIsModalOpen(true)}
                    >
                        <Plus className="w-4 h-4 mr-2" />
                        Upload Financials
                    </Button>
                </div>

                <AddFinancialModal
                    isOpen={isModalOpen}
                    onClose={() => setIsModalOpen(false)}
                    onSuccess={() => {
                        refetch();
                    }}
                    loanId={loanId}
                />
            </>
        );
    }

    return (
        <div className="space-y-6">
            {/* Header with Upload Button */}
            <div className="flex justify-between items-center">
                <h3 className="text-lg font-semibold text-black">Financial Data</h3>
                <Button
                    variant="primary"
                    size="sm"
                    onClick={() => setIsModalOpen(true)}
                >
                    <Plus className="w-4 h-4 mr-2" />
                    Upload Financials
                </Button>
            </div>

            {/* Financial Metrics Table */}
            <div className="bg-white border border-gray-200 rounded-lg overflow-hidden">
                <div className="overflow-x-auto">
                    <table className="min-w-full divide-y divide-gray-200">
                        <thead className="bg-gray-50">
                            <tr>
                                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                                    Period
                                </th>
                                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                                    Revenue
                                </th>
                                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                                    EBITDA
                                </th>
                                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                                    Total Debt
                                </th>
                                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                                    Total Assets
                                </th>
                                <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                                    FCF
                                </th>
                            </tr>
                        </thead>
                        <tbody className="bg-white divide-y divide-gray-200">
                            {financials.map((financial) => (
                                <tr key={financial.id} className="hover:bg-gray-50">
                                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-black">
                                        {format(new Date(financial.reporting_period), 'MMM yyyy')}
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-700 text-right font-tabular">
                                        {formatCurrency(financial.revenue)}
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-700 text-right font-tabular">
                                        {formatCurrency(financial.ebitda)}
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-700 text-right font-tabular">
                                        {formatCurrency(financial.total_debt)}
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-700 text-right font-tabular">
                                        {formatCurrency(financial.total_assets)}
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-700 text-right font-tabular">
                                        {formatCurrency(financial.free_cash_flow)}
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>

            {/* Key Ratios */}
            {financials.length > 0 && financials[0] && (
                <div className="bg-white border border-gray-200 rounded-lg p-6">
                    <h3 className="text-lg font-bold text-black mb-4">Key Ratios (Latest Period)</h3>
                    <div className="grid grid-cols-3 gap-6">
                        <div className="bg-gray-50 rounded-lg p-4 border border-gray-100">
                            <span className="text-xs uppercase tracking-widest text-gray-500 font-medium">
                                Debt / EBITDA
                            </span>
                            <div className="text-2xl font-bold text-black mt-2 font-tabular">
                                {calculateRatio(financials[0].total_debt, financials[0].ebitda)}
                            </div>
                        </div>
                        <div className="bg-gray-50 rounded-lg p-4 border border-gray-100">
                            <span className="text-xs uppercase tracking-widest text-gray-500 font-medium">
                                EBITDA Margin
                            </span>
                            <div className="text-2xl font-bold text-black mt-2 font-tabular">
                                {financials[0].revenue && financials[0].ebitda
                                    ? `${((financials[0].ebitda / financials[0].revenue) * 100).toFixed(1)}%`
                                    : 'N/A'}
                            </div>
                        </div>
                        <div className="bg-gray-50 rounded-lg p-4 border border-gray-100">
                            <span className="text-xs uppercase tracking-widest text-gray-500 font-medium">
                                Interest Coverage
                            </span>
                            <div className="text-2xl font-bold text-black mt-2 font-tabular">
                                {calculateRatio(financials[0].ebitda, financials[0].interest_expense)}
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {/* Add Financial Modal */}
            <AddFinancialModal
                isOpen={isModalOpen}
                onClose={() => setIsModalOpen(false)}
                onSuccess={() => {
                    refetch();
                }}
                loanId={loanId}
            />
        </div>
    );
}
