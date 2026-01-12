import { Leaf, Droplets, Users, Recycle, TrendingDown, Grid3x3 } from 'lucide-react';

interface ESGCategoryBadgeProps {
    category: string | null;
    size?: 'sm' | 'md';
}

const ESG_CATEGORIES = {
    carbon_emissions: {
        label: 'Carbon Emissions',
        icon: TrendingDown,
        color: 'bg-green-100 text-green-800 border-green-200',
    },
    renewable_energy: {
        label: 'Renewable Energy',
        icon: Leaf,
        color: 'bg-emerald-100 text-emerald-800 border-emerald-200',
    },
    dei_metrics: {
        label: 'DEI Metrics',
        icon: Users,
        color: 'bg-purple-100 text-purple-800 border-purple-200',
    },
    water_usage: {
        label: 'Water Usage',
        icon: Droplets,
        color: 'bg-blue-100 text-blue-800 border-blue-200',
    },
    waste_reduction: {
        label: 'Waste Reduction',
        icon: Recycle,
        color: 'bg-orange-100 text-orange-800 border-orange-200',
    },
    biodiversity: {
        label: 'Biodiversity',
        icon: Grid3x3,
        color: 'bg-teal-100 text-teal-800 border-teal-200',
    },
    social_impact: {
        label: 'Social Impact',
        icon: Users,
        color: 'bg-indigo-100 text-indigo-800 border-indigo-200',
    },
    other: {
        label: 'ESG - Other',
        icon: Leaf,
        color: 'bg-gray-100 text-gray-800 border-gray-200',
    },
};

export function ESGCategoryBadge({ category, size = 'sm' }: ESGCategoryBadgeProps) {
    if (!category) return null;

    const esgInfo = ESG_CATEGORIES[category as keyof typeof ESG_CATEGORIES];
    if (!esgInfo) return null;

    const Icon = esgInfo.icon;
    const sizeClasses = size === 'sm' ? 'px-2 py-0.5 text-xs' : 'px-3 py-1 text-sm';

    return (
        <span className={`inline-flex items-center gap-1 rounded-full border font-medium ${esgInfo.color} ${sizeClasses}`}>
            <Icon className="w-3 h-3" />
            {esgInfo.label}
        </span>
    );
}

export function getESGCategoryInfo(category: string | null) {
    if (!category) return null;
    return ESG_CATEGORIES[category as keyof typeof ESG_CATEGORIES] || null;
}
