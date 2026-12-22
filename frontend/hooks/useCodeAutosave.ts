"use client";

import {
    useCallback,
    useEffect,
    useRef,
    useState,
} from "react";

import {
    ApiError,
    saveSessionCode,
} from "@/lib/api";

import type {
    PracticeSession,
} from "@/lib/persistenceTypes";


export type SaveStatus =
    | "idle"
    | "unsaved"
    | "saving"
    | "saved"
    | "error";


interface UseCodeAutosaveOptions {
    session: PracticeSession | null;
    code: string;
    delay?: number;
}


interface SaveState {
    status: SaveStatus;
    error: string | null;
}


export function useCodeAutosave({
    session,
    code,
    delay = 1000,
}: UseCodeAutosaveOptions) {

    const [saveState, setSaveState] =
        useState<SaveState>({
            status: "idle",
            error: null,
        });

    const latestCodeRef = useRef(code);

    const lastSavedCodeRef =
        useRef<string | null>(null);

    const sessionIdRef =
        useRef<string | null>(null);

    const savingRef = useRef(false);

    const pendingSaveRef = useRef(false);

    const timerRef =
        useRef<ReturnType<typeof setTimeout> | null>(
            null
        );

    const generationRef = useRef(0);

    const sessionId = session?.id ?? null;

    const sessionStatus = session?.status;

    const initialSavedCode =
        session?.current_code ?? null;


    // Initialize tracking for the current session.

    useEffect(() => {

        generationRef.current += 1;

        sessionIdRef.current = sessionId;

        lastSavedCodeRef.current =
            initialSavedCode;

        savingRef.current = false;

        pendingSaveRef.current = false;

        return () => {

            generationRef.current += 1;

            sessionIdRef.current = null;

            if (timerRef.current !== null) {

                clearTimeout(timerRef.current);

                timerRef.current = null;
            }
        };

    }, [
        sessionId,
        sessionStatus,
        initialSavedCode,
    ]);


    // Persist the latest editor contents.

    const saveNow = useCallback(async () => {

        const currentSessionId =
            sessionIdRef.current;

        if (
            !currentSessionId ||
            sessionStatus !== "active"
        ) {
            return;
        }

        if (timerRef.current !== null) {

            clearTimeout(timerRef.current);

            timerRef.current = null;
        }

        if (savingRef.current) {

            pendingSaveRef.current = true;

            return;
        }

        const generation =
            generationRef.current;

        savingRef.current = true;

        try {

            do {

                pendingSaveRef.current = false;

                const codeToSave =
                    latestCodeRef.current;

                if (
                    codeToSave ===
                    lastSavedCodeRef.current
                ) {

                    setSaveState({
                        status: "saved",
                        error: null,
                    });

                    break;
                }

                setSaveState({
                    status: "saving",
                    error: null,
                });

                const updatedSession =
                    await saveSessionCode(
                        currentSessionId,
                        {
                            code: codeToSave,
                        }
                    );

                if (
                    generation !==
                    generationRef.current
                ) {
                    return;
                }

                lastSavedCodeRef.current =
                    updatedSession.current_code;

                const isCurrentCodeSaved =
                    latestCodeRef.current ===
                    updatedSession.current_code;

                setSaveState({
                    status: isCurrentCodeSaved
                        ? "saved"
                        : "unsaved",
                    error: null,
                });

            } while (pendingSaveRef.current);

        } catch (error: unknown) {

            if (
                generation !==
                generationRef.current
            ) {
                return;
            }

            const message =
                error instanceof ApiError
                    ? error.message
                    : "Unable to save your code.";

            setSaveState({
                status: "error",
                error: message,
            });

        } finally {

            if (
                generation ===
                generationRef.current
            ) {
                savingRef.current = false;
            }
        }

    }, [sessionStatus]);


    // Schedule a debounced save after editing.

    useEffect(() => {

        latestCodeRef.current = code;

        if (
            !sessionId ||
            sessionStatus !== "active"
        ) {
            return;
        }

        if (
            code === lastSavedCodeRef.current &&
            !savingRef.current
        ) {
            return;
        }

        const timer = setTimeout(() => {

            timerRef.current = null;

            void saveNow();

        }, delay);

        timerRef.current = timer;

        return () => {

            clearTimeout(timer);

            if (timerRef.current === timer) {
                timerRef.current = null;
            }
        };

    }, [
        code,
        sessionId,
        sessionStatus,
        delay,
        saveNow,
    ]);


    // Warn before leaving with unsaved changes.

    useEffect(() => {

        if (
            !sessionId ||
            sessionStatus !== "active"
        ) {
            return;
        }

        function handleBeforeUnload(
            event: BeforeUnloadEvent
        ) {

            if (
                latestCodeRef.current !==
                    lastSavedCodeRef.current ||
                savingRef.current
            ) {

                event.preventDefault();

                event.returnValue = true;
            }
        }

        window.addEventListener(
            "beforeunload",
            handleBeforeUnload
        );

        return () => {

            window.removeEventListener(
                "beforeunload",
                handleBeforeUnload
            );
        };

    }, [sessionId, sessionStatus]);

    const markCodeChanged = useCallback(
        (newCode: string) => {

            latestCodeRef.current = newCode;

            const alreadySaved =
                newCode === lastSavedCodeRef.current &&
                !savingRef.current;

            setSaveState({
                status: alreadySaved
                    ? "saved"
                    : "unsaved",
                error: null,
            });

        },
        []
    );


    return {
        saveStatus: saveState.status,
        saveError: saveState.error,
        saveNow,
        markCodeChanged,
    };
}