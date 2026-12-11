"use client";

import Editor from "@monaco-editor/react";

interface CodeEditorProps {
    code: string;
    onCodeChange: (code: string) => void;
}

export default function CodeEditor({
    code,
    onCodeChange,
}: CodeEditorProps) {

    return (
        <div className="flex h-full min-h-0 flex-col overflow-hidden rounded-lg border border-zinc-800 bg-zinc-900">

            <div className="flex shrink-0 items-center justify-between border-b border-zinc-800 px-4 py-3">

                <h2 className="font-semibold">
                    Code Editor
                </h2>

                <span className="text-sm text-zinc-400">
                    C++
                </span>

            </div>

            <div className="min-h-0 flex-1">
                <Editor
                    height="100%"
                    language="cpp"
                    theme="vs-dark"
                    value={code}
                    onChange={(value) => onCodeChange(value ?? "")}
                    options={{
                        fontSize: 15,
                        minimap: { enabled: false },
                        automaticLayout: true,
                        tabSize: 4,
                    }}
                />
            </div>

        </div>
    );
}