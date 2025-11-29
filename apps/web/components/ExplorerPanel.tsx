"use client";

import { useState, useEffect } from "react";
import { Search, ChevronRight, ChevronLeft, Building2, User, Hash, ExternalLink, Activity, FileText, TrendingUp, BarChart3 } from "lucide-react";

interface ExplorerPanelProps {
    selectedNode: any;
    onCloseNode: () => void;
    graphData: { nodes: any[]; links: any[] };
    visibleGroups: Record<string, boolean>;
    toggleGroup: (group: string) => void;
    onGraphAction: (action: any) => void;
}

export default function ExplorerPanel({
    selectedNode,
    onCloseNode,
    graphData,
    visibleGroups,
    toggleGroup,
    onGraphAction,
}: ExplorerPanelProps) {
    const [isCollapsed, setIsCollapsed] = useState(false);
    const [details, setDetails] = useState<any>(null);
    const [loadingDetails, setLoadingDetails] = useState(false);
    const [searchTerm, setSearchTerm] = useState("");
    const [suggestions, setSuggestions] = useState<any[]>([]);
    const [showSuggestions, setShowSuggestions] = useState(false);

    // Analytics Data
    const [topTopics, setTopTopics] = useState<any[]>([]);
    const [topCompanies, setTopCompanies] = useState<any[]>([]);
    const [loadingAnalytics, setLoadingAnalytics] = useState(false);

    // Fetch Analytics on Mount
    useEffect(() => {
        const fetchAnalytics = async () => {
            setLoadingAnalytics(true);
            try {
                const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
                const [topicsRes, companiesRes] = await Promise.all([
                    fetch(`${API_URL}/analytics/top-topics`),
                    fetch(`${API_URL}/analytics/top-companies`)
                ]);

                if (topicsRes.ok) setTopTopics(await topicsRes.json());
                if (companiesRes.ok) setTopCompanies(await companiesRes.json());
            } catch (error) {
                console.error("Failed to fetch analytics:", error);
            } finally {
                setLoadingAnalytics(false);
            }
        };

        fetchAnalytics();
    }, []);

    // Fetch details when a node is selected
    useEffect(() => {
        if (!selectedNode) {
            setDetails(null);
            return;
        }

        setLoadingDetails(true);
        setDetails(null);

        const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

        let endpoint = "";
        if (selectedNode.group === "Company") {
            endpoint = `${API_URL}/companies/${selectedNode.id}`;
        } else if (selectedNode.group === "Person") {
            endpoint = `${API_URL}/people/${selectedNode.id}`;
        } else if (selectedNode.group === "Topic") {
            endpoint = `${API_URL}/topics/${selectedNode.id}`;
        }

        if (endpoint) {
            fetch(endpoint)
                .then((res) => res.json())
                .then((data) => {
                    setDetails(data);
                    setLoadingDetails(false);
                })
                .catch((err) => {
                    console.error(err);
                    setLoadingDetails(false);
                });
        } else {
            setLoadingDetails(false);
        }
    }, [selectedNode]);

    const handleSearch = (term: string) => {
        setSearchTerm(term);
        if (term.trim()) {
            const lowerTerm = term.toLowerCase();
            // Filter nodes that match the search term
            const matches = graphData.nodes
                .filter(n => n.name.toLowerCase().includes(lowerTerm))
                .slice(0, 8); // Limit to 8 suggestions

            setSuggestions(matches);
            setShowSuggestions(true);
        } else {
            setSuggestions([]);
            setShowSuggestions(false);
        }
    };

    const selectSuggestion = (node: any) => {
        setSearchTerm(node.name);
        setShowSuggestions(false);
        onGraphAction({ type: "FOCUS", node_id: node.id });
    };

    if (isCollapsed) {
        return (
            <div className="absolute top-4 right-4 bottom-4 w-12 bg-white/90 backdrop-blur-md shadow-xl rounded-2xl border border-slate-200 z-20 flex flex-col items-center py-4 transition-all">
                <button
                    onClick={() => setIsCollapsed(false)}
                    className="p-2 bg-indigo-50 text-indigo-600 rounded-lg hover:bg-indigo-100 transition-colors"
                >
                    <ChevronLeft size={20} />
                </button>
                <div className="mt-8 flex flex-col gap-4 text-slate-400">
                    <Search size={20} />
                    <Activity size={20} />
                </div>
            </div>
        );
    }

    return (
        <div className="absolute top-4 right-4 bottom-4 w-96 bg-white/95 backdrop-blur-md shadow-2xl rounded-2xl border border-slate-200 z-20 flex flex-col transition-all overflow-hidden">
            {/* Header / Toggle */}
            <div className="p-4 border-b border-slate-100 flex items-center justify-between bg-white/50">
                <h2 className="font-bold text-slate-800 flex items-center gap-2">
                    <Activity size={18} className="text-indigo-600" />
                    Graph Explorer
                </h2>
                <button
                    onClick={() => setIsCollapsed(true)}
                    className="p-1 text-slate-400 hover:text-slate-600 transition-colors"
                >
                    <ChevronRight size={20} />
                </button>
            </div>

            {/* Stats / Toggles */}
            {!selectedNode && (
                <div className="p-4 border-b border-slate-100 grid grid-cols-3 gap-2 bg-slate-50/50">
                    <button
                        onClick={() => toggleGroup('Company')}
                        className={`p-2 rounded-xl border text-center transition-all ${visibleGroups['Company'] ? 'bg-indigo-50 border-indigo-100 opacity-100' : 'bg-white border-slate-100 opacity-50 grayscale'}`}
                    >
                        <div className={`text-xl font-bold ${visibleGroups['Company'] ? 'text-indigo-600' : 'text-slate-400'}`}>
                            {graphData.nodes.filter((n) => n.group === "Company").length}
                        </div>
                        <div className={`text-[10px] font-medium uppercase ${visibleGroups['Company'] ? 'text-indigo-400' : 'text-slate-400'}`}>
                            Companies
                        </div>
                    </button>

                    <button
                        onClick={() => toggleGroup('Topic')}
                        className={`p-2 rounded-xl border text-center transition-all ${visibleGroups['Topic'] ? 'bg-violet-50 border-violet-100 opacity-100' : 'bg-white border-slate-100 opacity-50 grayscale'}`}
                    >
                        <div className={`text-xl font-bold ${visibleGroups['Topic'] ? 'text-violet-600' : 'text-slate-400'}`}>
                            {graphData.nodes.filter((n) => n.group === "Topic").length}
                        </div>
                        <div className={`text-[10px] font-medium uppercase ${visibleGroups['Topic'] ? 'text-violet-400' : 'text-slate-400'}`}>
                            Topics
                        </div>
                    </button>

                    <button
                        onClick={() => toggleGroup('Person')}
                        className={`p-2 rounded-xl border text-center transition-all ${visibleGroups['Person'] ? 'bg-pink-50 border-pink-100 opacity-100' : 'bg-white border-slate-100 opacity-50 grayscale'}`}
                    >
                        <div className={`text-xl font-bold ${visibleGroups['Person'] ? 'text-pink-600' : 'text-slate-400'}`}>
                            {graphData.nodes.filter((n) => n.group === "Person").length}
                        </div>
                        <div className={`text-[10px] font-medium uppercase ${visibleGroups['Person'] ? 'text-pink-400' : 'text-slate-400'}`}>
                            People
                        </div>
                    </button>
                </div>
            )}

            {/* Type-Ahead Search */}
            <div className="p-4 border-b border-slate-100 bg-white relative z-10">
                <div className="relative group">
                    <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-400">
                        <Search size={16} />
                    </div>
                    <input
                        type="text"
                        className="block w-full pl-10 pr-4 py-2 bg-slate-50 border border-slate-200 rounded-xl text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 transition-all shadow-sm"
                        placeholder="Find a node..."
                        value={searchTerm}
                        onChange={(e) => handleSearch(e.target.value)}
                        onFocus={() => { if (searchTerm) setShowSuggestions(true); }}
                        onBlur={() => setTimeout(() => setShowSuggestions(false), 200)} // Delay to allow click
                    />

                    {/* Suggestions Dropdown */}
                    {showSuggestions && suggestions.length > 0 && (
                        <div className="absolute top-full left-0 right-0 mt-2 bg-white rounded-xl shadow-xl border border-slate-100 overflow-hidden z-50 max-h-64 overflow-y-auto">
                            {suggestions.map((node, i) => (
                                <button
                                    key={i}
                                    onClick={() => selectSuggestion(node)}
                                    className="w-full text-left px-4 py-3 hover:bg-slate-50 flex items-center gap-3 border-b border-slate-50 last:border-0 transition-colors"
                                >
                                    <div className={`w-8 h-8 rounded-lg flex items-center justify-center text-white text-xs font-bold shrink-0
                                        ${node.group === "Company" ? "bg-indigo-500" :
                                            node.group === "Topic" ? "bg-violet-500" : "bg-pink-500"}`}
                                    >
                                        {node.group === "Company" && <Building2 size={14} />}
                                        {node.group === "Topic" && <Hash size={14} />}
                                        {node.group === "Person" && <User size={14} />}
                                    </div>
                                    <div>
                                        <div className="text-sm font-medium text-slate-700">{node.name}</div>
                                        <div className="text-[10px] text-slate-400 uppercase tracking-wider">{node.group}</div>
                                    </div>
                                </button>
                            ))}
                        </div>
                    )}
                </div>
            </div>

            {/* Content Area */}
            <div className="flex-1 overflow-y-auto p-4 bg-slate-50/30">
                {selectedNode ? (
                    // Node Details View
                    <div className="animate-in fade-in slide-in-from-right-4 duration-300">
                        <button
                            onClick={onCloseNode}
                            className="mb-4 text-xs font-medium text-slate-500 hover:text-indigo-600 flex items-center gap-1"
                        >
                            <ChevronLeft size={14} /> Back to Dashboard
                        </button>

                        <div className="flex items-start gap-3 mb-6">
                            <div
                                className={`w-12 h-12 rounded-xl flex items-center justify-center text-white shadow-md shrink-0
                ${selectedNode.group === "Company"
                                        ? "bg-indigo-600"
                                        : selectedNode.group === "Topic"
                                            ? "bg-violet-500"
                                            : "bg-pink-500"
                                    }`}
                            >
                                {selectedNode.group === "Company" && <Building2 size={24} />}
                                {selectedNode.group === "Topic" && <Hash size={24} />}
                                {selectedNode.group === "Person" && <User size={24} />}
                            </div>
                            <div>
                                <h3 className="text-xl font-bold text-slate-900 leading-tight">
                                    {selectedNode.name}
                                </h3>
                                <span className="text-xs font-bold text-slate-500 uppercase tracking-wider">
                                    {selectedNode.group}
                                </span>
                            </div>
                        </div>

                        {loadingDetails ? (
                            <div className="flex justify-center py-8">
                                <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-indigo-600"></div>
                            </div>
                        ) : (
                            <div className="space-y-6">
                                {selectedNode.group === "Company" && details && (
                                    <>
                                        {details.homepage_url && (
                                            <a
                                                href={details.homepage_url}
                                                target="_blank"
                                                rel="noopener noreferrer"
                                                className="flex items-center gap-2 text-sm text-indigo-600 hover:text-indigo-700 font-medium p-2 bg-indigo-50 rounded-lg border border-indigo-100 justify-center mb-4"
                                            >
                                                Visit Website <ExternalLink size={14} />
                                            </a>
                                        )}

                                        {/* Registry Data (NEW) */}
                                        {details.registry_data && (
                                            <div className="grid grid-cols-2 gap-2 mb-6">
                                                {details.registry_data.jurisdiction && (
                                                    <div className="p-2 bg-slate-50 rounded-lg border border-slate-100">
                                                        <div className="text-[10px] text-slate-400 uppercase font-bold mb-1">Jurisdiction</div>
                                                        <div className="text-xs font-medium text-slate-700 flex items-center gap-1">
                                                            <Building2 size={10} className="text-indigo-400" />
                                                            {details.registry_data.jurisdiction}
                                                        </div>
                                                    </div>
                                                )}
                                                {details.registry_data.industry && (
                                                    <div className="p-2 bg-slate-50 rounded-lg border border-slate-100">
                                                        <div className="text-[10px] text-slate-400 uppercase font-bold mb-1">Industry</div>
                                                        <div className="text-xs font-medium text-slate-700 flex items-center gap-1">
                                                            <Hash size={10} className="text-violet-400" />
                                                            {details.registry_data.industry}
                                                        </div>
                                                    </div>
                                                )}
                                                {details.registry_data.hq_location && (
                                                    <div className="col-span-2 p-2 bg-slate-50 rounded-lg border border-slate-100">
                                                        <div className="text-[10px] text-slate-400 uppercase font-bold mb-1">Headquarters</div>
                                                        <div className="text-xs font-medium text-slate-700 flex items-center gap-1">
                                                            <Building2 size={10} className="text-slate-400" />
                                                            {details.registry_data.hq_location}
                                                        </div>
                                                    </div>
                                                )}
                                            </div>
                                        )}

                                        {/* Strategic Topics */}
                                        {details.top_topics && details.top_topics.length > 0 && (
                                            <div>
                                                <h4 className="text-xs font-bold text-slate-400 uppercase mb-3 flex items-center gap-2">
                                                    <Hash size={12} /> Strategic Topics
                                                </h4>
                                                <div className="flex flex-wrap gap-2">
                                                    {details.top_topics.map((t: any, i: number) => (
                                                        <span
                                                            key={i}
                                                            className="px-2.5 py-1 bg-violet-50 text-violet-700 text-xs font-medium rounded-full border border-violet-100"
                                                        >
                                                            {t.label}
                                                        </span>
                                                    ))}
                                                </div>
                                            </div>
                                        )}

                                        {/* Innovation Profile (NEW) */}
                                        {details.innovation_profile && (
                                            <div className="mt-6">
                                                <h4 className="text-xs font-bold text-slate-400 uppercase mb-3 flex items-center gap-2">
                                                    <TrendingUp size={12} /> Innovation Profile
                                                </h4>

                                                {/* Tech Classes */}
                                                {details.innovation_profile.top_tech_classes && details.innovation_profile.top_tech_classes.length > 0 && (
                                                    <div className="flex flex-wrap gap-1.5 mb-4">
                                                        {details.innovation_profile.top_tech_classes.map((tc: string, i: number) => (
                                                            <span key={i} className="px-2 py-0.5 bg-emerald-50 text-emerald-700 text-[10px] font-medium rounded border border-emerald-100">
                                                                {tc}
                                                            </span>
                                                        ))}
                                                    </div>
                                                )}

                                                {/* Recent Patents */}
                                                {details.innovation_profile.recent_patents && details.innovation_profile.recent_patents.length > 0 && (
                                                    <div className="space-y-2">
                                                        {details.innovation_profile.recent_patents.map((p: any, i: number) => (
                                                            <div key={i} className="p-2 bg-white rounded border border-slate-100 shadow-sm">
                                                                <div className="text-xs font-medium text-slate-800 leading-snug mb-1">{p.title}</div>
                                                                <div className="flex items-center justify-between">
                                                                    <span className="text-[10px] text-slate-400">{p.date}</span>
                                                                    <span className="text-[10px] text-emerald-600 bg-emerald-50 px-1 rounded">{p.tech_class}</span>
                                                                </div>
                                                            </div>
                                                        ))}
                                                    </div>
                                                )}
                                            </div>
                                        )}

                                        {/* Key People */}
                                        {details.key_people && details.key_people.length > 0 && (
                                            <div className="mt-6">
                                                <h4 className="text-xs font-bold text-slate-400 uppercase mb-3 flex items-center gap-2">
                                                    <User size={12} /> Key People
                                                </h4>
                                                <div className="space-y-2">
                                                    {details.key_people.map((p: any, i: number) => (
                                                        <div
                                                            key={i}
                                                            className="flex items-center justify-between p-2 bg-white rounded-lg border border-slate-100 shadow-sm"
                                                        >
                                                            <span className="text-sm font-medium text-slate-700">
                                                                {p.name}
                                                            </span>
                                                            <span className="text-[10px] text-slate-500 bg-slate-50 px-1.5 py-0.5 rounded border border-slate-200">
                                                                {p.role}
                                                            </span>
                                                        </div>
                                                    ))}
                                                </div>
                                            </div>
                                        )}

                                        {/* Recent Events (NEW) */}
                                        {details.recent_events && details.recent_events.length > 0 && (
                                            <div className="mt-6">
                                                <h4 className="text-xs font-bold text-slate-400 uppercase mb-3 flex items-center gap-2">
                                                    <Activity size={12} /> Recent Events
                                                </h4>
                                                <div className="relative border-l border-slate-200 ml-2 space-y-4 py-2">
                                                    {details.recent_events.map((e: any, i: number) => (
                                                        <div key={i} className="pl-4 relative">
                                                            <div className="absolute -left-1.5 top-1.5 w-3 h-3 bg-white border-2 border-indigo-400 rounded-full"></div>
                                                            <div className="text-[10px] text-slate-400 mb-0.5">{e.date}</div>
                                                            <div className="text-xs font-bold text-slate-700">{e.type}</div>
                                                            <div className="text-xs text-slate-600 leading-snug">{e.headline}</div>
                                                        </div>
                                                    ))}
                                                </div>
                                            </div>
                                        )}

                                        {/* Recent Documents Section */}
                                        {details.recent_documents && details.recent_documents.length > 0 && (
                                            <div className="mt-6">
                                                <h4 className="text-xs font-bold text-slate-400 uppercase mb-3 flex items-center gap-2">
                                                    <FileText size={12} /> Recent Filings
                                                </h4>
                                                <div className="space-y-3">
                                                    {details.recent_documents.map((doc: any, i: number) => (
                                                        <div key={i} className="p-3 bg-white rounded-lg border border-slate-100 shadow-sm hover:border-indigo-200 transition-colors group">
                                                            <div className="flex items-center justify-between mb-2 pb-2 border-b border-slate-50">
                                                                <div className="flex items-center gap-2">
                                                                    <span className="text-[10px] font-bold text-indigo-600 bg-indigo-50 px-1.5 py-0.5 rounded uppercase">
                                                                        {doc.type}
                                                                    </span>
                                                                    <span className="text-[10px] text-slate-400">
                                                                        {doc.date}
                                                                    </span>
                                                                </div>
                                                                {doc.url && (
                                                                    <a
                                                                        href={doc.url}
                                                                        target="_blank"
                                                                        rel="noopener noreferrer"
                                                                        className="text-slate-400 hover:text-indigo-600 transition-colors"
                                                                        title="View Source File"
                                                                    >
                                                                        <ExternalLink size={12} />
                                                                    </a>
                                                                )}
                                                            </div>
                                                            <div className="text-sm font-medium text-slate-700 leading-snug mb-1">
                                                                {doc.title}
                                                            </div>
                                                        </div>
                                                    ))}
                                                </div>
                                            </div>
                                        )}
                                    </>
                                )}

                                {/* Person Details */}
                                {selectedNode.group === "Person" && details && (
                                    <div>
                                        <h4 className="text-xs font-bold text-slate-400 uppercase mb-3 flex items-center gap-2">
                                            <Building2 size={12} /> Board Memberships
                                        </h4>
                                        <div className="space-y-2">
                                            {details.affiliations && details.affiliations.map((c: any, i: number) => (
                                                <div key={i} className="flex items-center justify-between p-3 bg-white rounded-lg border border-slate-100 shadow-sm">
                                                    <span className="text-sm font-medium text-slate-700">{c.name}</span>
                                                    <span className="text-[10px] text-slate-500 bg-slate-50 px-1.5 py-0.5 rounded border border-slate-200">{c.role}</span>
                                                </div>
                                            ))}
                                        </div>
                                    </div>
                                )}

                                {/* Topic Details */}
                                {selectedNode.group === "Topic" && details && (
                                    <div>
                                        <h4 className="text-xs font-bold text-slate-400 uppercase mb-3 flex items-center gap-2">
                                            <Building2 size={12} /> Companies Focused on This
                                        </h4>
                                        <div className="space-y-2">
                                            {details.companies && details.companies.map((c: any, i: number) => (
                                                <div key={i} className="flex items-center justify-between p-3 bg-white rounded-lg border border-slate-100 shadow-sm">
                                                    <span className="text-sm font-medium text-slate-700">{c.name}</span>
                                                    <div className="w-20 bg-slate-100 rounded-full h-1.5 overflow-hidden">
                                                        <div className="bg-violet-500 h-full" style={{ width: `${Math.min(c.weight * 10, 100)}%` }}></div>
                                                    </div>
                                                </div>
                                            ))}
                                        </div>
                                    </div>
                                )}
                            </div>
                        )}
                    </div>
                ) : (
                    // Data Explorer View
                    <div className="space-y-8 animate-in fade-in duration-300">

                        {/* Top Topics */}
                        <div>
                            <h4 className="text-xs font-bold text-slate-400 uppercase mb-3 flex items-center gap-2">
                                <TrendingUp size={14} /> Trending Topics
                            </h4>
                            {loadingAnalytics ? (
                                <div className="space-y-2">
                                    {[1, 2, 3].map(i => (
                                        <div key={i} className="h-10 bg-slate-100 rounded-lg animate-pulse"></div>
                                    ))}
                                </div>
                            ) : (
                                <div className="space-y-2">
                                    {topTopics.slice(0, 5).map((topic, i) => (
                                        <button
                                            key={i}
                                            onClick={() => onGraphAction({ type: "FOCUS", node_id: topic.id })}
                                            className="w-full flex items-center justify-between p-3 bg-white rounded-xl border border-slate-100 hover:border-violet-200 hover:bg-violet-50 transition-all group"
                                        >
                                            <div className="flex items-center gap-3">
                                                <div className="w-8 h-8 rounded-lg bg-violet-100 text-violet-600 flex items-center justify-center font-bold text-xs">
                                                    #{i + 1}
                                                </div>
                                                <span className="font-medium text-slate-700 group-hover:text-violet-700 text-sm">
                                                    {topic.label}
                                                </span>
                                            </div>
                                            <span className="text-xs font-bold text-slate-400 bg-slate-50 px-2 py-1 rounded-full">
                                                {topic.count}
                                            </span>
                                        </button>
                                    ))}
                                </div>
                            )}
                        </div>

                        {/* Top Companies */}
                        <div>
                            <h4 className="text-xs font-bold text-slate-400 uppercase mb-3 flex items-center gap-2">
                                <BarChart3 size={14} /> Top Companies
                            </h4>
                            {loadingAnalytics ? (
                                <div className="space-y-2">
                                    {[1, 2, 3].map(i => (
                                        <div key={i} className="h-10 bg-slate-100 rounded-lg animate-pulse"></div>
                                    ))}
                                </div>
                            ) : (
                                <div className="space-y-2">
                                    {topCompanies.slice(0, 5).map((company, i) => (
                                        <button
                                            key={i}
                                            onClick={() => onGraphAction({ type: "FOCUS", node_id: company.id })}
                                            className="w-full flex items-center justify-between p-3 bg-white rounded-xl border border-slate-100 hover:border-indigo-200 hover:bg-indigo-50 transition-all group"
                                        >
                                            <div className="flex items-center gap-3">
                                                <div className="w-8 h-8 rounded-lg bg-indigo-100 text-indigo-600 flex items-center justify-center font-bold text-xs">
                                                    #{i + 1}
                                                </div>
                                                <span className="font-medium text-slate-700 group-hover:text-indigo-700 text-sm">
                                                    {company.name}
                                                </span>
                                            </div>
                                            <span className="text-xs font-bold text-slate-400 bg-slate-50 px-2 py-1 rounded-full">
                                                {company.count}
                                            </span>
                                        </button>
                                    ))}
                                </div>
                            )}
                        </div>

                    </div>
                )}
            </div>
        </div>
    );
}
