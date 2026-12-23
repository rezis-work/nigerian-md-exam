"use client";

import React from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

export interface CitationPreview {
  index: number;
  title: string;
  authority_label?: string;
  source_authority?: string;
  owner_id?: string;
}

interface Props {
  content: string;
  className?: string;
  citations?: CitationPreview[];
  showInlineCitations?: boolean;
  onCitationClick?: (citationIndex: number) => void;
}

const CITE_SPLIT_RE = /(\s*\[\d+\])/g;

function decorateCitations(
  children: React.ReactNode,
  citations: CitationPreview[] | undefined,
  showInlineCitations: boolean,
  onCitationClick?: (citationIndex: number) => void
): React.ReactNode {
  return React.Children.map(children, (child) => {
    if (typeof child === "string") {
      if (!CITE_SPLIT_RE.test(child)) return child;
      const parts = child.split(CITE_SPLIT_RE);
      return parts.map((part, i) => {
        const match = part.match(/^\s*\[(\d+)\]$/);
        if (!match) return part;
        if (!showInlineCitations) return null;
        const num = Number(match[1]);
        const meta = citations?.find((c) => c.index === num);
        const tooltipLabel = meta
          ? `${meta.title}${meta.authority_label ? ` • ${meta.authority_label}` : ""}`
          : `Source reference [${num}] — click to view below`;
        return (
          <span key={i} className="relative inline-block group/cite align-baseline mx-0.5">
            <button
              type="button"
              onClick={() => onCitationClick?.(num)}
              className="inline-flex items-center justify-center align-super text-[10px] font-semibold leading-none min-w-[16px] h-[16px] px-1 rounded-md bg-slate-100 text-slate-600 border border-slate-200/90 hover:bg-emerald-600 hover:text-white hover:border-emerald-600 transition-colors cursor-pointer"
              title={tooltipLabel}
              aria-label={tooltipLabel}
            >
              {num}
            </button>
            <span
              role="tooltip"
              className="pointer-events-none opacity-0 group-hover/cite:opacity-100 transition-opacity duration-150 absolute bottom-full left-1/2 -translate-x-1/2 mb-1.5 z-40 w-60 max-w-[72vw] rounded-lg bg-slate-900 text-white px-2.5 py-2 text-[11px] leading-snug shadow-lg text-left"
            >
              <span className="block text-[9.5px] font-bold uppercase tracking-wider text-emerald-300">
                Source [{num}]{meta?.authority_label ? ` • ${meta.authority_label}` : ""}
              </span>
              <span className="block font-medium text-white mt-0.5 line-clamp-2">
                {meta ? meta.title : "Verified clinical guideline reference"}
              </span>
              <span className="block text-[10px] text-slate-300 mt-1">
                Click to inspect full excerpt below
              </span>
            </span>
          </span>
        );
      });
    }
    if (React.isValidElement<{ children?: React.ReactNode }>(child) && child.props.children) {
      return React.cloneElement(child, {
        children: decorateCitations(
          child.props.children,
          citations,
          showInlineCitations,
          onCitationClick
        ),
      });
    }
    return child;
  });
}

function normalizeMedicalMarkdown(raw: string): string {
  // Ensure ATX headings like "###Dose" or "#Malaria" (followed by a letter, not "#1") have a space so react-markdown parses them cleanly
  return (raw || "").replace(/^([ \t]*#{1,6})([A-Za-z])/gm, "$1 $2");
}

export function MarkdownRenderer({
  content,
  className = "",
  citations,
  showInlineCitations = true,
  onCitationClick,
}: Props) {
  const normalized = normalizeMedicalMarkdown(content);
  return (
    <div className={`medical-prose text-[14.5px] text-slate-800 leading-[1.68] ${className}`}>
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          h1: ({ children }) => (
            <h1 className="text-[17px] font-extrabold text-slate-950 mt-4 mb-2 pb-1.5 border-b border-slate-100 first:mt-0">
              {children}
            </h1>
          ),
          h2: ({ children }) => (
            <h2 className="text-[15.5px] font-bold text-slate-900 mt-4 mb-1.5 tracking-tight first:mt-0">
              {children}
            </h2>
          ),
          h3: ({ children }) => (
            <h3 className="text-[14px] font-bold text-emerald-900 mt-3.5 mb-1.5 flex items-center gap-1.5 first:mt-0">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-500 inline-block shrink-0" />
              {children}
            </h3>
          ),
          h4: ({ children }) => (
            <h4 className="text-[13.5px] font-bold text-slate-800 mt-3 mb-1 first:mt-0">
              {children}
            </h4>
          ),
          h5: ({ children }) => (
            <h5 className="text-[13px] font-bold text-slate-700 mt-2.5 mb-1 first:mt-0">
              {children}
            </h5>
          ),
          h6: ({ children }) => (
            <h6 className="text-[12.5px] font-bold uppercase tracking-wide text-slate-600 mt-2 mb-1 first:mt-0">
              {children}
            </h6>
          ),
          p: ({ children }) => (
            <p className="mb-3 last:mb-0 leading-[1.68]">
              {decorateCitations(children, citations, showInlineCitations, onCitationClick)}
            </p>
          ),
          ul: ({ children }) => (
            <ul className="list-disc pl-5 mb-3 space-y-1.5 marker:text-emerald-600">{children}</ul>
          ),
          ol: ({ children }) => (
            <ol className="list-decimal pl-5 mb-3 space-y-1.5 marker:font-bold marker:text-emerald-700">
              {children}
            </ol>
          ),
          li: ({ children }) => (
            <li className="leading-[1.62] pl-0.5">
              {decorateCitations(children, citations, showInlineCitations, onCitationClick)}
            </li>
          ),
          strong: ({ children }) => (
            <strong className="font-semibold text-slate-950">
              {decorateCitations(children, citations, showInlineCitations, onCitationClick)}
            </strong>
          ),
          blockquote: ({ children }) => (
            <blockquote className="border-l-4 border-emerald-500 bg-emerald-50/70 rounded-r-xl px-4 py-2.5 my-3 text-slate-800 text-[13.5px]">
              {decorateCitations(children, citations, showInlineCitations, onCitationClick)}
            </blockquote>
          ),
          code: ({ children, className: codeCls }) => {
            const isBlock = Boolean(codeCls);
            if (isBlock) {
              return (
                <code className="block bg-slate-900 text-slate-100 rounded-xl p-3.5 text-xs font-mono overflow-x-auto my-2.5">
                  {children}
                </code>
              );
            }
            return (
              <code className="bg-slate-100 text-emerald-900 px-1.5 py-0.5 rounded-md font-mono text-[12.5px]">
                {children}
              </code>
            );
          },
          table: ({ children }) => (
            <div className="overflow-x-auto my-3.5 rounded-xl border border-slate-200 shadow-2xs">
              <table className="min-w-full divide-y divide-slate-200 text-[13px]">{children}</table>
            </div>
          ),
          thead: ({ children }) => (
            <thead className="bg-slate-100/95 text-slate-800 font-bold">{children}</thead>
          ),
          tbody: ({ children }) => <tbody className="divide-y divide-slate-100 bg-white">{children}</tbody>,
          tr: ({ children }) => <tr className="even:bg-slate-50/50 hover:bg-emerald-50/30 transition-colors">{children}</tr>,
          th: ({ children }) => <th className="px-3.5 py-2.5 text-left font-bold text-slate-900">{children}</th>,
          td: ({ children }) => (
            <td className="px-3.5 py-2.5 text-slate-700 align-top leading-relaxed">
              {decorateCitations(children, citations, showInlineCitations, onCitationClick)}
            </td>
          ),
          hr: () => <hr className="my-3.5 border-slate-200" />,
        }}
      >
        {normalized}
      </ReactMarkdown>
    </div>
  );
}
