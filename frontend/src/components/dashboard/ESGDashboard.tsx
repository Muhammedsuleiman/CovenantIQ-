import { useQuery } from '@tanstack/react-query';
import { Leaf, TrendingDown, Target, Award } from 'lucide-react';
import api from '../../lib/api';
import type { Covenant } from '../../types';
import { ESGCategoryBadge, getESGCategoryInfo } from '../ui/ESGBadge';

interface ESGDashboardProps {
    userId?: string;
}

export function ESGDashboard({ userId }: ESGDashboardProps) {
    // Fetch all covenants for the user
    const { data: allCovenants, isLoading } = useQuery<Covenant[]>({
        queryKey: ['esg-covenants', userId],
        queryFn: async () => {
            const res = await api.get(`/api/covenants`);
            return res.data;
        },
    });

    // Filter ESG covenants
    const esgCovenants = allCovenants?.filter(c => c.covenant_type === 'esg' || c.esg_category) || [];

    // Calculate ESG metrics
    const totalESGCovenants = esgCovenants.length;
    const compliantESG = esgCovenants.filter(c => c.latest_status === 'compliant').length;
    const complianceRate = totalESGCovenants > 0 ? (compliantESG / totalESGCovenants) * 100 : 0;

    // Group by category
    const categoryBreakdown = esgCovenants.reduce((acc, covenant) => {
        const category = covenant.esg_category || 'other';
        acc[category] = (acc[category] || 0) + 1;
        return acc;
    }, {} as Record<string, number>);

    if (isLoading) {
        return (
            <div className="flex justify-center py-12">
                <div className="text-gray-500">Loading ESG data...</div>
            </div>
        );
    }

    if (esgCovenants.length === 0) {
        return (
            <div className="text-center py-12 bg-gradient-to-br from-green-50 to-emerald-50 rounded-lg border border-green-200">
                <Leaf className="w-16 h-16 text-green-600 mx-auto mb-4" />
                <h3 className="text-lg font-semibold text-black mb-2">No ESG Covenants Yet</h3>
                <p className="text-sm text-gray-600 max-w-md mx-auto">
                    Upload sustainability-linked loan agreements to start tracking ESG performance metrics
                </p>
            </div>
        );
    }

    return (
        <div className="space-y-6">
            {/* ESG Overview Cards */}
            <div className="grid grid-cols-3 gap-6">
                <div className="bg-gradient-to-br from-green-50 to-emerald-50 rounded-lg p-6 border border-green-200">
                    <div className="flex items-center justify-between mb-2">
                        <span className="text-xs uppercase tracking-widest text-green-700 font-medium">
                            ESG Covenants
                        </span>
                        <Leaf className="w-5 h-5 text-green-600" />
                    </div>
                    <div className="text-3xl font-bold text-black font-tabular">{totalESGCovenants}</div>
                    <p className="text-xs text-green-700 mt-1">Sustainability-linked terms</p>
                </div>

                <div className="bg-gradient-to-br from-blue-50 to-cyan-50 rounded-lg p-6 border border-blue-200">
                    <div className="flex items-center justify-between mb-2">
                        <span className="text-xs uppercase tracking-widest text-blue-700 font-medium">
                            Compliance Rate
                        </span>
                        <Award className="w-5 h-5 text-blue-600" />
                    </div>
                    <div className="text-3xl font-bold text-black font-tabular">{complianceRate.toFixed(0)}%</div>
                    <p className="text-xs text-blue-700 mt-1">{compliantESG} of {totalESGCovenants} compliant</p>
                </div>

                <div className="bg-gradient-to-br from-purple-50 to-indigo-50 rounded-lg p-6 border border-purple-200">
                    <div className="flex items-center justify-between mb-2">
                        <span className="text-xs uppercase tracking-widest text-purple-700 font-medium">
                            ESG Categories
                        </span>
                        <Target className="w-5 h-5 text-purple-600" />
                    </div>
                    <div className="text-3xl font-bold text-black font-tabular">{Object.keys(categoryBreakdown).length}</div>
                    <p className="text-xs text-purple-700 mt-1">Distinct metrics tracked</p>
                </div>
            </div>

            {/* Category Breakdown */}
            <div className="bg-white border border-gray-200 rounded-lg p-6">
                <h3 className="text-lg font-bold text-black mb-4 flex items-center gap-2">
                    <TrendingDown className="w-5 h-5 text-green-600" />
                    ESG Metrics Breakdown
                </h3>
                <div className="grid grid-cols-2 gap-4">
                    {Object.entries(categoryBreakdown).map(([category, count]) => {
                        const info = getESGCategoryInfo(category);
                        return (
                            <div key={category} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg border border-gray-100">
                                <div className="flex items-center gap-3">
                                    <ESGCategoryBadge category={category} size="md" />
                                </div>
                                <span className="text-2xl font-bold text-black font-tabular">{count}</span>
                            </div>
                        );
                    })}
                </div>
            </div>

            {/* Recent ESG Covenants */}
            <div className="bg-white border border-gray-200 rounded-lg p-6">
                <h3 className="text-lg font-bold text-black mb-4">Recent ESG Covenants</h3>
                <div className="space-y-3">
                    {esgCovenants.slice(0, 5).map((covenant) => (
                        <div key={covenant.id} className="flex items-center justify-between p-4 border border-gray-200 rounded-lg hover:border-gray-300 transition-colors">
                            <div className="flex-1">
                                <div className="flex items-center gap-2 mb-1">
                                    <h4 className="font-semibold text-black">{covenant.covenant_name}</h4>
                                    <ESGCategoryBadge category={covenant.esg_category} />
                                </div>
                                <p className="text-xs text-gray-500">{covenant.description?.substring(0, 100)}...</p>
                            </div>
                            <div className="flex items-center gap-4 ml-4">
                                {covenant.latest_value && (
                                    <div className="text-right">
                                        <div className="text-xl font-bold text-black font-tabular">{covenant.latest_value.toFixed(2)}</div>
                                        <div className="text-xs text-gray-500">Current</div>
                                    </div>
                                )}
                                <div className={`px-3 py-1 rounded-full text-xs font-medium ${covenant.latest_status === 'compliant' ? 'bg-green-100 text-green-800' :
                                        covenant.latest_status === 'warning' ? 'bg-yellow-100 text-yellow-800' :
                                            covenant.latest_status === 'breach' ? 'bg-red-100 text-red-800' :
                                                'bg-gray-100 text-gray-800'
                                    }`}>
                                    {covenant.latest_status?.toUpperCase() || 'PENDING'}
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            </div>

            {/* Info Banner */}
            <div className="bg-gradient-to-r from-green-50 via-emerald-50 to-teal-50 border border-green-200 rounded-lg p-6">
                <div className="flex items-start gap-4">
                    <Leaf className="w-6 h-6 text-green-600 shrink-0 mt-1" />
                    <div>
                        <h4 className="font-semibold text-black mb-2">Sustainability-Linked Lending</h4>
                        <p className="text-sm text-gray-700 leading-relaxed">
                            Your portfolio includes <span className="font-semibold text-green-700">{totalESGCovenants} ESG-linked covenants</span> tracking
                            environmental, social, and governance performance. Maintaining compliance may result in favorable interest rate adjustments
                            (green premiums/discounts) and demonstrates commitment to sustainable finance principles.
                        </p>
                    </div>
                </div>
            </div>
        </div>
    );
}
