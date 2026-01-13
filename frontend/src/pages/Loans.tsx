import { useState, useMemo } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { Plus, Filter, ChevronRight, Search, X, Download } from 'lucide-react';
import api from '../lib/api';
import type { LoanAgreement } from '../types';
import Layout from '../components/layout/Layout';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';
import { LoanUploadModal } from '../components/loans/LoanUploadModal';
import { formatCurrency } from '../lib/utils';
import { exportToCSV, formatDateForExport, formatCurrencyForExport, type ExportColumn } from '../lib/export';
import { toast } from 'react-hot-toast';

export default function Loans() {
    const [isUploadModalOpen, setIsUploadModalOpen] = useState(false);
    const [showFilters, setShowFilters] = useState(false);
    const queryClient = useQueryClient();
    const [searchQuery, setSearchQuery] = useState('');
    const [statusFilter, setStatusFilter] = useState<string[]>([]);
    const [minAmount, setMinAmount] = useState('');
    const [maxAmount, setMaxAmount] = useState('');

    const { data: loans, isLoading, error } = useQuery<LoanAgreement[]>({
        queryKey: ['loans'],
        queryFn: async () => {
            const res = await api.get('/api/loans/');
            return res.data;
        },
    });

    // Debug: log the response
    console.log('Loans data:', loans);
    console.log('Is loading:', isLoading);
    console.log('Error:', error);

    // Filter and search logic
    const filteredLoans = useMemo(() => {
        if (!loans) return [];

        return loans.filter(loan => {
            // Search filter
            if (searchQuery) {
                const query = searchQuery.toLowerCase();
                const matchesSearch =
                    loan.borrower_name?.toLowerCase().includes(query) ||
                    loan.lender?.toLowerCase().includes(query);
                if (!matchesSearch) return false;
            }

            // Status filter
            if (statusFilter.length > 0 && loan.status) {
                if (!statusFilter.includes(loan.status)) return false;
            }

            // Amount range filter
            if (minAmount && loan.loan_amount) {
                if (loan.loan_amount < parseFloat(minAmount)) return false;
            }
            if (maxAmount && loan.loan_amount) {
                if (loan.loan_amount > parseFloat(maxAmount)) return false;
            }

            return true;
        });
    }, [loans, searchQuery, statusFilter, minAmount, maxAmount]);

    const toggleStatusFilter = (status: string) => {
        setStatusFilter(prev =>
            prev.includes(status)
                ? prev.filter(s => s !== status)
                : [...prev, status]
        );
    };

    const clearFilters = () => {
        setSearchQuery('');
        setStatusFilter([]);
        setMinAmount('');
        setMaxAmount('');
    };

    const hasActiveFilters = searchQuery || statusFilter.length > 0 || minAmount || maxAmount;

    const handleExport = () => {
        const columns: ExportColumn[] = [
            { key: 'borrower_name', label: 'Borrower' },
            { key: 'lender', label: 'Lender' },
            {
                key: 'loan_amount',
                label: 'Loan Amount',
                format: (value) => formatCurrencyForExport(value)
            },
            { key: 'currency', label: 'Currency' },
            {
                key: 'origination_date',
                label: 'Origination Date',
                format: (value) => formatDateForExport(value)
            },
            {
                key: 'maturity_date',
                label: 'Maturity Date',
                format: (value) => formatDateForExport(value)
            },
            { key: 'status', label: 'Status' },
            { key: 'covenant_count', label: 'Covenant Count' }
        ];

        const timestamp = new Date().toISOString().split('T')[0];
        const filename = `loans_export_${timestamp}.csv`;

        exportToCSV(filteredLoans, columns, filename);
    };

    return (
        <Layout
            title="Loans"
            maxWidth="normal"
            actions={
                <div className="flex gap-3">
                    <Button
                        variant="secondary"
                        size="sm"
                        onClick={handleExport}
                        disabled={!loans || loans.length === 0}
                        className="hidden sm:flex"
                    >
                        <Download className="w-4 h-4 mr-2" />
                        Export
                    </Button>
                    <Button
                        variant={showFilters || hasActiveFilters ? "primary" : "secondary"}
                        size="sm"
                        className="hidden sm:flex"
                        onClick={() => setShowFilters(!showFilters)}
                    >
                        <Filter className="w-4 h-4 mr-2" />
                        Filter {hasActiveFilters && `(${statusFilter.length + (minAmount ? 1 : 0) + (maxAmount ? 1 : 0)})`}
                    </Button>
                    <Button onClick={() => setIsUploadModalOpen(true)}>
                        <Plus className="w-4 h-4 mr-2" />
                        Add Loan
                    </Button>
                </div>
            }
        >
            {/* Search Bar */}
            <div className="mb-4">
                <div className="relative">
                    <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                    <input
                        type="text"
                        placeholder="Search by borrower or lender..."
                        value={searchQuery}
                        onChange={(e) => setSearchQuery(e.target.value)}
                        className="w-full pl-10 pr-10 py-2.5 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-black text-sm"
                    />
                    {searchQuery && (
                        <button
                            onClick={() => setSearchQuery('')}
                            className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600"
                        >
                            <X className="w-4 h-4" />
                        </button>
                    )}
                </div>
            </div>

            {/* Filter Panel */}
            {showFilters && (
                <div className="mb-4 p-4 bg-white border border-gray-200 rounded-lg space-y-4">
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

                    {/* Status Filter */}
                    <div>
                        <label className="block text-xs font-medium text-gray-700 mb-2">Status</label>
                        <div className="flex flex-wrap gap-2">
                            {['compliant', 'warning', 'breach'].map(status => (
                                <button
                                    key={status}
                                    onClick={() => toggleStatusFilter(status)}
                                    className={`px-3 py-1.5 text-xs rounded-full border transition-colors ${
                                        statusFilter.includes(status)
                                            ? 'bg-black text-white border-black'
                                            : 'bg-white text-gray-700 border-gray-200 hover:border-gray-300'
                                    }`}
                                >
                                    {status.charAt(0).toUpperCase() + status.slice(1)}
                                </button>
                            ))}
                        </div>
                    </div>

                    {/* Amount Range */}
                    <div>
                        <label className="block text-xs font-medium text-gray-700 mb-2">Loan Amount Range</label>
                        <div className="grid grid-cols-2 gap-3">
                            <input
                                type="number"
                                placeholder="Min amount"
                                value={minAmount}
                                onChange={(e) => setMinAmount(e.target.value)}
                                className="px-3 py-2 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-black"
                            />
                            <input
                                type="number"
                                placeholder="Max amount"
                                value={maxAmount}
                                onChange={(e) => setMaxAmount(e.target.value)}
                                className="px-3 py-2 text-sm border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-black"
                            />
                        </div>
                    </div>
                </div>
            )}

            <div className="bg-white border border-gray-200 rounded-xl overflow-hidden">
                {isLoading ? (
                    <div className="p-12 text-center text-gray-400 text-sm">Loading loans...</div>
                ) : !loans || loans.length === 0 ? (
                    <div className="p-12 text-center">
                        <p className="text-gray-500 text-sm">No loans yet. Add your first loan agreement.</p>
                    </div>
                ) : filteredLoans.length === 0 ? (
                    <div className="p-12 text-center">
                        <p className="text-gray-500 text-sm mb-2">No loans match your filters</p>
                        <button
                            onClick={clearFilters}
                            className="text-xs text-black hover:underline"
                        >
                            Clear filters
                        </button>
                    </div>
                ) : (
                    <>
                        {/* Results count */}
                        <div className="px-5 py-3 bg-gray-50 border-b border-gray-200">
                            <p className="text-xs text-gray-600">
                                Showing <span className="font-semibold text-black">{filteredLoans.length}</span> of{' '}
                                <span className="font-semibold text-black">{loans.length}</span> loans
                            </p>
                        </div>
                        <div className="divide-y divide-gray-100">
                            {filteredLoans.map((loan) => (
                            <Link
                                key={loan.id}
                                to={`/loans/${loan.id}`}
                                className="flex items-center gap-6 p-5 hover:bg-gray-50 transition-colors group"
                            >
                                {/* Avatar */}
                                <div className="w-10 h-10 rounded-full bg-gray-100 flex items-center justify-center shrink-0">
                                    <span className="text-sm font-medium text-gray-700">
                                        {loan.borrower_name?.substring(0, 2).toUpperCase() || 'NA'}
                                    </span>
                                </div>

                                {/* Info */}
                                <div className="flex-1 min-w-0">
                                    <div className="flex items-center gap-3 mb-1">
                                        <h3 className="text-sm font-semibold text-black truncate">
                                            {loan.borrower_name || 'Unnamed Borrower'}
                                        </h3>
                                        <Badge variant={
                                            loan.status === 'compliant' ? 'success' :
                                                loan.status === 'warning' ? 'warning' : 'danger'
                                        }>
                                            {loan.status?.toUpperCase() || 'UNKNOWN'}
                                        </Badge>
                                    </div>
                                    <div className="flex items-center gap-4 text-xs text-gray-500">
                                        <span>{formatCurrency(loan.loan_amount || 0)}</span>
                                        <span>•</span>
                                        <span>{loan.covenant_count || 0} Covenants</span>
                                    </div>
                                </div>

                                {/* Arrow */}
                                <ChevronRight className="w-5 h-5 text-gray-400 group-hover:text-black transition-colors shrink-0" />
                            </Link>
                        ))}
                        </div>
                    </>
                )}
            </div>

            <LoanUploadModal
                isOpen={isUploadModalOpen}
                onClose={() => setIsUploadModalOpen(false)}
                onSuccess={() => {
                    queryClient.invalidateQueries({ queryKey: ['loans'] });
                    toast.success('Loan uploaded! AI extraction in progress...');
                }}
            />
        </Layout>
    );
}
