"use client";

import Editor from "@monaco-editor/react";

interface CodeEditorProps {
    code: string;
    onCodeChange: (code: string) => void;
    readOnly?: boolean;
}

export default function CodeEditor({
    code,
    onCodeChange,
    readOnly = false,
}: CodeEditorProps) {

    return (
        <div className="as-editor flex min-w-0 min-h-0 flex-col overflow-hidden rounded-xl border border-zinc-800 bg-zinc-900">

            <div className="flex shrink-0 items-center justify-between border-b border-zinc-800 px-4 py-2.5">

                <h2 className="text-sm font-semibold">
                    Code Editor
                </h2>

                <div className="flex items-center gap-3">
                    {readOnly && (
                        <span className="rounded-md border border-zinc-700 bg-zinc-800 px-2 py-1 text-xs text-zinc-400">
                            Read only
                        </span>
                    )}

                    <span className="text-sm text-zinc-400">
                        C++
                    </span>

                </div>

            </div>

            <div className="min-h-0 flex-1">
                <Editor
                    height="100%"
                    loading={<span role="status" className="text-sm text-zinc-400">Loading editor…</span>}
                    language="cpp"
                    theme="vs-dark"
                    value={code}
                    onChange={(value) => onCodeChange(value ?? "")}
                    options={{
                        ariaLabel: "C++ solution",
                        fontSize: 14,
                        lineHeight: 22,
                        padding: { top: 12, bottom: 12 },
                        scrollBeyondLastLine: false,
                        lineNumbersMinChars: 3,
                        scrollbar: { verticalScrollbarSize: 10 },
                        minimap: { enabled: false },
                        automaticLayout: true,
                        tabSize: 4,
                        readOnly,
                    }}
                />
            </div>

        </div>
    );
}