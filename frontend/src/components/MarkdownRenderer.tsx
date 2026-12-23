"use client";

import React from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

interface Props {
  content: string;
  className?: string;
  onCitationClick?: (citationIndex: number) => void;
}

const CITE_SPLIT_RE = /(\[\d+\])/g;

function decorateCitations(
  children: React.ReactNode,
  onCitationClick?: (citationIndex: number) => void
): React.ReactNode {
  return React.Children.map(children, (child) => {
    if (typeof child === "string") {
      if (!CITE_SPLIT_RE.test(child)) return child;
      const parts = child.split(CITE_SPLIT_RE);
      return parts.map((part, i) => {
        const match = part.match(/^\[(\d+)\]$/);
        if (!match) return part;
        const num = Number(match[1]);
        return (
          <button
            key={i}
            type="button"
            onClick={() => onCitationClick?.(num)}
            className="inline-flex items-center justify-center align-super text-[10px] font-bold leading-none min-w-[16px] h-[16px] px-1 mx-0.5 rounded-full bg-emerald-100 text-emerald-800 border border-emerald-200 hover:bg-emerald-600 hover:text-white transition-colors cursor-pointer"
            title={`View reference [${num}]`}
          >
            {num}
          </button>
        );
      });
    }
    if (React.isValidElement<{ children?: React.ReactNode }>(child) && child.props.children) {
      return React.cloneElement(child, {
        children: decorateCitations(child.props.children, onCitationClick),
      });
    }
    return child;
  });
}

function normalizeMedicalMarkdown(raw: string): string {
  // Ensure ATX headings like "###Dose" or "#Malaria" (followed by a letter, not "#1") have a space so react-markdown parses them cleanly
  return (raw || "").replace(/^([ \t]*#{1,6})([A-Za-z])/gm, "$1 $2");
}

export function MarkdownRenderer({ content, className = "", onCitationClick }: Props) {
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
              {decorateCitations(children, onCitationClick)}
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
              {decorateCitations(children, onCitationClick)}
            </li>
          ),
          strong: ({ children }) => (
            <strong className="font-semibold text-slate-950">
              {decorateCitations(children, onCitationClick)}
            </strong>
          ),
          blockquote: ({ children }) => (
            <blockquote className="border-l-4 border-emerald-500 bg-emerald-50/70 rounded-r-xl px-4 py-2.5 my-3 text-slate-800 text-[13.5px]">
              {children}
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
              {decorateCitations(children, onCitationClick)}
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
