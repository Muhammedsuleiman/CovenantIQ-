import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { X } from 'lucide-react';
import api from '../../lib/api';
import { Button } from '../ui/Button';
import { toast } from 'react-hot-toast';

interface AddFinancialModalProps {
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
    loanId: string;
}

interface FinancialFormData {
    reporting_period: string;
    revenue: string;
    ebitda: string;
    total_debt: string;
    total_assets: string;
    total_equity: string;
    cash_and_equivalents: string;
    interest_expense: string;
    capex: string;
    free_cash_flow: string;
}

export function AddFinancialModal({
    isOpen,
    onClose,
    onSuccess,
    loanId
}: AddFinancialModalProps) {
    const [formData, setFormData] = useState<FinancialFormData>({
        reporting_period: '',
        revenue: '',
        ebitda: '',
        total_debt: '',
        total_assets: '',
        total_equity: '',
        cash_and_equivalents: '',
        interest_expense: '',
        capex: '',
        free_cash_flow: ''
    });

    const [errors, setErrors] = useState<Partial<FinancialFormData>>({});

    const addFinancialMutation = useMutation({
        mutationFn: async (data: FinancialFormData) => {
            const payload = {
                reporting_period: data.reporting_period,
                revenue: data.revenue ? parseFloat(data.revenue) : null,
                ebitda: data.ebitda ? parseFloat(data.ebitda) : null,
                total_debt: data.total_debt ? parseFloat(data.total_debt) : null,
                total_assets: data.total_assets ? parseFloat(data.total_assets) : null,
                total_equity: data.total_equity ? parseFloat(data.total_equity) : null,
                cash_and_equivalents: data.cash_and_equivalents ? parseFloat(data.cash_and_equivalents) : null,
                interest_expense: data.interest_expense ? parseFloat(data.interest_expense) : null,
                capex: data.capex ? parseFloat(data.capex) : null,
                free_cash_flow: data.free_cash_flow ? parseFloat(data.free_cash_flow) : null
            };
            await api.post(`/api/loans/${loanId}/financials`, payload);
        },
        onSuccess: () => {
            setFormData({
                reporting_period: '',
                revenue: '',
                ebitda: '',
                total_debt: '',
                total_assets: '',
                total_equity: '',
                cash_and_equivalents: '',
                interest_expense: '',
                capex: '',
                free_cash_flow: ''
            });
            setErrors({});
            toast.success('Financial data added successfully');
            onSuccess();
            onClose();
        },
        onError: (error: any) => {
            console.error('Error adding financial data:', error);
            toast.error(error.response?.data?.detail || 'Failed to add financial data. Please try again.');
        }
    });

    const validateForm = (): boolean => {
        const newErrors: Partial<FinancialFormData> = {};

        if (!formData.reporting_period) {
            newErrors.reporting_period = 'Reporting period is required';
        }

        // At least one financial metric should be provided
        const hasAnyValue = Object.entries(formData).some(
            ([key, value]) => key !== 'reporting_period' && value && value.trim() !== ''
        );

        if (!hasAnyValue) {
            toast.error('Please provide at least one financial metric');
            return false;
        }

        setErrors(newErrors);
        return Object.keys(newErrors).length === 0;
    };

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();

        if (validateForm()) {
            addFinancialMutation.mutate(formData);
        }
    };

    const handleChange = (field: keyof FinancialFormData, value: string) => {
        setFormData(prev => ({ ...prev, [field]: value }));
        if (errors[field]) {
            setErrors(prev => ({ ...prev, [field]: undefined }));
        }
    };

    if (!isOpen) return null;

    return (
        <div className="fixed inset-0 z-50 overflow-y-auto">
            <div className="flex items-center justify-center min-h-screen px-4 pt-4 pb-20 text-center sm:block sm:p-0">
                {/* Backdrop */}
                <div
                    className="fixed inset-0 transition-opacity bg-gray-500 bg-opacity-75"
                    onClick={onClose}
                />

                {/* Modal */}
                <div className="inline-block align-bottom bg-white rounded-lg text-left overflow-hidden shadow-xl transform transition-all sm:my-8 sm:align-middle sm:max-w-2xl sm:w-full">
                    <form onSubmit={handleSubmit}>
                        {/* Header */}
                        <div className="bg-white px-6 pt-6 pb-4 border-b border-gray-200">
                            <div className="flex items-center justify-between">
                                <h3 className="text-lg font-semibold text-black">
                                    Upload Financial Data
                                </h3>
                                <button
                                    type="button"
                                    onClick={onClose}
                                    className="text-gray-400 hover:text-gray-500 transition-colors"
                                >
                                    <X className="w-5 h-5" />
                                </button>
                            </div>
                            <p className="mt-2 text-sm text-gray-600">
                                Add quarterly or annual financial statements
                            </p>
                        </div>

                        {/* Body */}
                        <div className="bg-white px-6 py-5 space-y-6 max-h-[60vh] overflow-y-auto">
                            {/* Reporting Period */}
                            <div>
                                <label htmlFor="reporting_period" className="block text-sm font-medium text-gray-700 mb-1">
                                    Reporting Period <span className="text-red-500">*</span>
                                </label>
                                <input
                                    type="date"
                                    id="reporting_period"
                                    value={formData.reporting_period}
                                    onChange={(e) => handleChange('reporting_period', e.target.value)}
                                    className={`w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-black ${
                                        errors.reporting_period ? 'border-red-500' : 'border-gray-200'
                                    }`}
                                />
                                {errors.reporting_period && (
                                    <p className="mt-1 text-xs text-red-600">{errors.reporting_period}</p>
                                )}
                            </div>

                            {/* Income Statement Section */}
                            <div className="border-t border-gray-200 pt-4">
                                <h4 className="text-sm font-semibold text-black mb-3">Income Statement</h4>
                                <div className="grid grid-cols-2 gap-4">
                                    <div>
                                        <label htmlFor="revenue" className="block text-sm font-medium text-gray-700 mb-1">
                                            Revenue
                                        </label>
                                        <input
                                            type="text"
                                            id="revenue"
                                            value={formData.revenue}
                                            onChange={(e) => handleChange('revenue', e.target.value)}
                                            placeholder="e.g., 15000000"
                                            className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-black"
                                        />
                                    </div>

                                    <div>
                                        <label htmlFor="ebitda" className="block text-sm font-medium text-gray-700 mb-1">
                                            EBITDA
                                        </label>
                                        <input
                                            type="text"
                                            id="ebitda"
                                            value={formData.ebitda}
                                            onChange={(e) => handleChange('ebitda', e.target.value)}
                                            placeholder="e.g., 5000000"
                                            className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-black"
                                        />
                                    </div>

                                    <div>
                                        <label htmlFor="interest_expense" className="block text-sm font-medium text-gray-700 mb-1">
                                            Interest Expense
                                        </label>
                                        <input
                                            type="text"
                                            id="interest_expense"
                                            value={formData.interest_expense}
                                            onChange={(e) => handleChange('interest_expense', e.target.value)}
                                            placeholder="e.g., 500000"
                                            className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-black"
                                        />
                                    </div>

                                    <div>
                                        <label htmlFor="capex" className="block text-sm font-medium text-gray-700 mb-1">
                                            CapEx
                                        </label>
                                        <input
                                            type="text"
                                            id="capex"
                                            value={formData.capex}
                                            onChange={(e) => handleChange('capex', e.target.value)}
                                            placeholder="e.g., 1000000"
                                            className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-black"
                                        />
                                    </div>
                                </div>
                            </div>

                            {/* Balance Sheet Section */}
                            <div className="border-t border-gray-200 pt-4">
                                <h4 className="text-sm font-semibold text-black mb-3">Balance Sheet</h4>
                                <div className="grid grid-cols-2 gap-4">
                                    <div>
                                        <label htmlFor="total_assets" className="block text-sm font-medium text-gray-700 mb-1">
                                            Total Assets
                                        </label>
                                        <input
                                            type="text"
                                            id="total_assets"
                                            value={formData.total_assets}
                                            onChange={(e) => handleChange('total_assets', e.target.value)}
                                            placeholder="e.g., 50000000"
                                            className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-black"
                                        />
                                    </div>

                                    <div>
                                        <label htmlFor="total_debt" className="block text-sm font-medium text-gray-700 mb-1">
                                            Total Debt
                                        </label>
                                        <input
                                            type="text"
                                            id="total_debt"
                                            value={formData.total_debt}
                                            onChange={(e) => handleChange('total_debt', e.target.value)}
                                            placeholder="e.g., 20000000"
                                            className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-black"
                                        />
                                    </div>

                                    <div>
                                        <label htmlFor="total_equity" className="block text-sm font-medium text-gray-700 mb-1">
                                            Total Equity
                                        </label>
                                        <input
                                            type="text"
                                            id="total_equity"
                                            value={formData.total_equity}
                                            onChange={(e) => handleChange('total_equity', e.target.value)}
                                            placeholder="e.g., 30000000"
                                            className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-black"
                                        />
                                    </div>

                                    <div>
                                        <label htmlFor="cash_and_equivalents" className="block text-sm font-medium text-gray-700 mb-1">
                                            Cash & Equivalents
                                        </label>
                                        <input
                                            type="text"
                                            id="cash_and_equivalents"
                                            value={formData.cash_and_equivalents}
                                            onChange={(e) => handleChange('cash_and_equivalents', e.target.value)}
                                            placeholder="e.g., 3000000"
                                            className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-black"
                                        />
                                    </div>
                                </div>
                            </div>

                            {/* Cash Flow Section */}
                            <div className="border-t border-gray-200 pt-4">
                                <h4 className="text-sm font-semibold text-black mb-3">Cash Flow Statement</h4>
                                <div className="grid grid-cols-2 gap-4">
                                    <div>
                                        <label htmlFor="free_cash_flow" className="block text-sm font-medium text-gray-700 mb-1">
                                            Free Cash Flow
                                        </label>
                                        <input
                                            type="text"
                                            id="free_cash_flow"
                                            value={formData.free_cash_flow}
                                            onChange={(e) => handleChange('free_cash_flow', e.target.value)}
                                            placeholder="e.g., 4000000"
                                            className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-black"
                                        />
                                    </div>
                                </div>
                            </div>

                            {/* Info Box */}
                            <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
                                <p className="text-xs text-blue-800">
                                    💡 Enter financial values without commas or currency symbols. Example: 15000000 for €15M
                                </p>
                            </div>
                        </div>

                        {/* Footer */}
                        <div className="bg-gray-50 px-6 py-4 flex justify-end gap-3">
                            <Button
                                type="button"
                                variant="secondary"
                                onClick={onClose}
                                disabled={addFinancialMutation.isPending}
                            >
                                Cancel
                            </Button>
                            <Button
                                type="submit"
                                variant="primary"
                                disabled={addFinancialMutation.isPending}
                            >
                                {addFinancialMutation.isPending ? 'Uploading...' : 'Upload Financials'}
                            </Button>
                        </div>
                    </form>
                </div>
            </div>
        </div>
    );
}
