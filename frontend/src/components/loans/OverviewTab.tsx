import type { LoanAgreement } from '../../types';
import { format } from 'date-fns';

interface OverviewTabProps {
    loan: LoanAgreement;
}

export function OverviewTab({ loan }: OverviewTabProps) {
    const extractionResult = loan.ai_extraction_result;

    return (
        <div className="space-y-6">
            {/* Basic Information Card */}
            <div className="bg-white border border-gray-200 rounded-lg p-6">
                <h3 className="text-lg font-bold text-black mb-4">Loan Details</h3>
                <div className="grid grid-cols-2 gap-6">
                    <div>
                        <span className="text-xs uppercase tracking-widest text-gray-500 font-medium">Borrower</span>
                        <p className="text-base text-black mt-1">{loan.borrower_name || 'Not specified'}</p>
                    </div>
                    <div>
                        <span className="text-xs uppercase tracking-widest text-gray-500 font-medium">Status</span>
                        <p className="text-base text-black mt-1 capitalize">
                            <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${loan.status === 'active' ? 'bg-green-100 text-green-800' :
                                loan.status === 'matured' ? 'bg-gray-100 text-gray-800' :
                                    'bg-red-100 text-red-800'
                                }`}>
                                {loan.status}
                            </span>
                        </p>
                    </div>
                    <div>
                        <span className="text-xs uppercase tracking-widest text-gray-500 font-medium">Loan Amount</span>
                        <p className="text-base text-black font-tabular mt-1">
                            {loan.currency} {loan.loan_amount?.toLocaleString() || 'N/A'}
                        </p>
                    </div>
                    <div>
                        <span className="text-xs uppercase tracking-widest text-gray-500 font-medium">Currency</span>
                        <p className="text-base text-black mt-1">{loan.currency}</p>
                    </div>
                    <div>
                        <span className="text-xs uppercase tracking-widest text-gray-500 font-medium">Origination Date</span>
                        <p className="text-base text-black mt-1">
                            {loan.origination_date ? format(new Date(loan.origination_date), 'MMMM d, yyyy') : 'N/A'}
                        </p>
                    </div>
                    <div>
                        <span className="text-xs uppercase tracking-widest text-gray-500 font-medium">Maturity Date</span>
                        <p className="text-base text-black mt-1">
                            {loan.maturity_date ? format(new Date(loan.maturity_date), 'MMMM d, yyyy') : 'N/A'}
                        </p>
                    </div>
                </div>
            </div>

            {/* AI Extraction Results */}
            {extractionResult && (
                <div className="bg-white border border-gray-200 rounded-lg p-6">
                    <h3 className="text-lg font-bold text-black mb-4">AI Extraction Summary</h3>
                    <div className="space-y-4">
                        {extractionResult.lender && (
                            <div>
                                <span className="text-xs uppercase tracking-widest text-gray-500 font-medium">Lender</span>
                                <p className="text-base text-black mt-1">{extractionResult.lender}</p>
                            </div>
                        )}
                        {extractionResult.interest_rate && (
                            <div>
                                <span className="text-xs uppercase tracking-widest text-gray-500 font-medium">Interest Rate</span>
                                <p className="text-base text-black mt-1">{extractionResult.interest_rate}</p>
                            </div>
                        )}
                        {extractionResult.purpose && (
                            <div>
                                <span className="text-xs uppercase tracking-widest text-gray-500 font-medium">Loan Purpose</span>
                                <p className="text-base text-black mt-1">{extractionResult.purpose}</p>
                            </div>
                        )}
                        {extractionResult.key_terms && extractionResult.key_terms.length > 0 && (
                            <div>
                                <span className="text-xs uppercase tracking-widest text-gray-500 font-medium">Key Terms</span>
                                <ul className="mt-2 space-y-1">
                                    {extractionResult.key_terms.map((term: string, index: number) => (
                                        <li key={index} className="text-sm text-gray-700 flex items-start">
                                            <span className="text-gray-400 mr-2">•</span>
                                            <span>{term}</span>
                                        </li>
                                    ))}
                                </ul>
                            </div>
                        )}
                    </div>
                </div>
            )}

            {/* Extraction Status */}
            <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
                <div className="flex items-center justify-between">
                    <div>
                        <span className="text-xs uppercase tracking-widest text-gray-500 font-medium">AI Extraction Status</span>
                        <p className="text-sm text-black mt-1 capitalize flex items-center gap-2">
                            <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${loan.ai_extraction_status === 'completed' ? 'bg-green-100 text-green-800' :
                                loan.ai_extraction_status === 'processing' ? 'bg-blue-100 text-blue-800' :
                                    loan.ai_extraction_status === 'failed' ? 'bg-red-100 text-red-800' :
                                        'bg-yellow-100 text-yellow-800'
                                }`}>
                                {loan.ai_extraction_status}
                            </span>
                        </p>
                    </div>
                    {loan.ai_extraction_status === 'processing' && (
                        <div className="text-xs text-gray-500">Analyzing document...</div>
                    )}
                </div>
            </div>
        </div>
    );
}
