import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { X } from 'lucide-react';
import api from '../../lib/api';
import { Button } from '../ui/Button';
import { toast } from 'react-hot-toast';

interface AddMeasurementModalProps {
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
    covenantId: string;
    covenantName: string;
    thresholdValue?: number;
    thresholdOperator?: string;
}

interface MeasurementFormData {
    measurement_date: string;
    actual_value: string;
    notes: string;
}

export function AddMeasurementModal({
    isOpen,
    onClose,
    onSuccess,
    covenantId,
    covenantName,
    thresholdValue,
    thresholdOperator
}: AddMeasurementModalProps) {
    const [formData, setFormData] = useState<MeasurementFormData>({
        measurement_date: new Date().toISOString().split('T')[0],
        actual_value: '',
        notes: ''
    });

    const [errors, setErrors] = useState<Partial<MeasurementFormData>>({});

    const addMeasurementMutation = useMutation({
        mutationFn: async (data: MeasurementFormData) => {
            const payload = {
                measurement_date: data.measurement_date,
                actual_value: parseFloat(data.actual_value),
                notes: data.notes || null
            };
            await api.post(`/api/covenants/${covenantId}/measurements`, payload);
        },
        onSuccess: () => {
            setFormData({
                measurement_date: new Date().toISOString().split('T')[0],
                actual_value: '',
                notes: ''
            });
            setErrors({});
            toast.success('Measurement added successfully');
            onSuccess();
            onClose();
        },
        onError: (error: any) => {
            console.error('Error adding measurement:', error);
            toast.error(error.response?.data?.detail || 'Failed to add measurement. Please try again.');
        }
    });

    const validateForm = (): boolean => {
        const newErrors: Partial<MeasurementFormData> = {};

        if (!formData.measurement_date) {
            newErrors.measurement_date = 'Date is required';
        }

        if (!formData.actual_value || formData.actual_value.trim() === '') {
            newErrors.actual_value = 'Value is required';
        } else if (isNaN(parseFloat(formData.actual_value))) {
            newErrors.actual_value = 'Must be a valid number';
        }

        setErrors(newErrors);
        return Object.keys(newErrors).length === 0;
    };

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();

        if (validateForm()) {
            addMeasurementMutation.mutate(formData);
        }
    };

    const handleChange = (field: keyof MeasurementFormData, value: string) => {
        setFormData(prev => ({ ...prev, [field]: value }));
        // Clear error when user starts typing
        if (errors[field]) {
            setErrors(prev => ({ ...prev, [field]: undefined }));
        }
    };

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
                <div className="inline-block align-bottom bg-white rounded-lg text-left overflow-hidden shadow-xl transform transition-all sm:my-8 sm:align-middle sm:max-w-lg sm:w-full">
                    <form onSubmit={handleSubmit}>
                        {/* Header */}
                        <div className="bg-white px-6 pt-6 pb-4 border-b border-gray-200">
                            <div className="flex items-center justify-between">
                                <h3 className="text-lg font-semibold text-black">
                                    Add Measurement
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
                                {covenantName}
                            </p>
                            {thresholdValue && thresholdOperator && (
                                <p className="mt-1 text-xs text-gray-500">
                                    Threshold: {getOperatorSymbol(thresholdOperator)} {thresholdValue}
                                </p>
                            )}
                        </div>

                        {/* Body */}
                        <div className="bg-white px-6 py-5 space-y-4">
                            {/* Measurement Date */}
                            <div>
                                <label htmlFor="measurement_date" className="block text-sm font-medium text-gray-700 mb-1">
                                    Measurement Date <span className="text-red-500">*</span>
                                </label>
                                <input
                                    type="date"
                                    id="measurement_date"
                                    value={formData.measurement_date}
                                    onChange={(e) => handleChange('measurement_date', e.target.value)}
                                    className={`w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-black ${
                                        errors.measurement_date ? 'border-red-500' : 'border-gray-200'
                                    }`}
                                    max={new Date().toISOString().split('T')[0]}
                                />
                                {errors.measurement_date && (
                                    <p className="mt-1 text-xs text-red-600">{errors.measurement_date}</p>
                                )}
                            </div>

                            {/* Actual Value */}
                            <div>
                                <label htmlFor="actual_value" className="block text-sm font-medium text-gray-700 mb-1">
                                    Actual Value <span className="text-red-500">*</span>
                                </label>
                                <input
                                    type="text"
                                    id="actual_value"
                                    value={formData.actual_value}
                                    onChange={(e) => handleChange('actual_value', e.target.value)}
                                    placeholder="e.g., 3.5"
                                    className={`w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-black ${
                                        errors.actual_value ? 'border-red-500' : 'border-gray-200'
                                    }`}
                                />
                                {errors.actual_value && (
                                    <p className="mt-1 text-xs text-red-600">{errors.actual_value}</p>
                                )}
                                <p className="mt-1 text-xs text-gray-500">
                                    Enter the measured value for this reporting period
                                </p>
                            </div>

                            {/* Notes */}
                            <div>
                                <label htmlFor="notes" className="block text-sm font-medium text-gray-700 mb-1">
                                    Notes <span className="text-gray-400">(Optional)</span>
                                </label>
                                <textarea
                                    id="notes"
                                    value={formData.notes}
                                    onChange={(e) => handleChange('notes', e.target.value)}
                                    placeholder="Add any relevant notes or context..."
                                    rows={3}
                                    className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-black resize-none"
                                />
                            </div>

                            {/* Info Box */}
                            <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
                                <p className="text-xs text-blue-800">
                                    💡 The system will automatically calculate the covenant status and trigger alerts if thresholds are breached or predicted to breach.
                                </p>
                            </div>
                        </div>

                        {/* Footer */}
                        <div className="bg-gray-50 px-6 py-4 flex justify-end gap-3">
                            <Button
                                type="button"
                                variant="secondary"
                                onClick={onClose}
                                disabled={addMeasurementMutation.isPending}
                            >
                                Cancel
                            </Button>
                            <Button
                                type="submit"
                                variant="primary"
                                disabled={addMeasurementMutation.isPending}
                            >
                                {addMeasurementMutation.isPending ? 'Adding...' : 'Add Measurement'}
                            </Button>
                        </div>
                    </form>
                </div>
            </div>
        </div>
    );
}
