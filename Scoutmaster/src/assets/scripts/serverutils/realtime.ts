import { supabase } from "../auth";
import i18n from "../localization";
import {
    hydrate,
    addTeam,
    initTeamsAPI,
    initMatchesAPI,
    useCompKey,
    setCustom,
    setCompKey,
    getCompKey,
    updateScore,
    deleteMatch,
    deleteTeam,
    addSection,
    addSectionToStorage,
    deleteSectionFromStorage,
    updateSection,
    addQuestionToStorage,
    deleteQuestion,
    updateQuestion,
    updateSectionIndexes,
    moveQuestion,
    addMatch,
    updateSummary,
    addMatchToStorage,
    updateTeamQuestion,
    updateNote,
} from "../localstorage";
import {
    setAdmin,
    addInvite,
    addMember,
    deleteInvite,
    deleteMember,
} from "../localstorage/group";
import { errorToast } from "../misc/toastmanager";

const serverURL = import.meta.env.VITE_PYTHON_SERVER_URL;
const serverBaseURL = serverURL?.startsWith("http")
    ? serverURL
    : `https://${serverURL}`;
const websocketBaseURL = serverBaseURL.replace(/^http/, "ws");

let socket: WebSocket | null = null;
let isConnecting: Boolean = false;
let reconnectTimeout: ReturnType<typeof setTimeout> | null = null;
let isIntentionallyClosed = false;
let isHydrated = false;
let onHydratedCallback: (() => void) | null = null;

export function registerHydrationListener(callback: () => void) {
    onHydratedCallback = callback;
    if (isHydrated) callback();
}

export function resetHydrationState() {
    isHydrated = false;
}

const pendingRequests = new Map<
    string,
    {
        resolve: (value: boolean) => void;
        reject: (reason?: unknown) => void;
        timeout: ReturnType<typeof setTimeout>;
    }
>();

export async function connectToSession(): Promise<WebSocket | null> {
    if (socket?.readyState === WebSocket.OPEN) {
        return socket;
    }

    isConnecting = true;
    isIntentionallyClosed = false;

    const {
        data: { session },
    } = await supabase.auth.getSession();

    const isExpired = session?.expires_at
        ? session.expires_at * 1000 <= Date.now()
        : true;

    if (!session || isExpired) {
        console.warn("Session expired or invalid. Redirecting to sign in");
        disconnectFromSession();
        window.location.hash = "/signin";
        return null;
    }

    const accessToken = session.access_token;
    socket = new WebSocket(`${websocketBaseURL}/ws?token=${accessToken}`);

    socket.onopen = () => {
        console.log("Realtime connection established");
    };

    socket.onerror = (error) => {
        console.error("Realtime connection error:", error);
    };

    socket.onclose = (event) => {
        console.log("Realtime connection closed:", event.code, event.reason);
        socket = null;
        isConnecting = false;
        if (!isIntentionallyClosed) {
            reconnectTimeout = setTimeout(() => {
                connectToSession();
            }, 2000);
        }
    };

    socket.onmessage = (event) => {
        if (typeof event.data !== "string") {
            console.log("WebSocket non-text message:", event.data);
            return;
        }

        try {
            const message = JSON.parse(event.data);

            console.log("WebSocket JSON message:", message);

            if (message?.type === "confirm") {
                const requestId = message.requestId;

                if (!requestId) {
                    console.error("Confirmation missing requestId");
                    return;
                }

                const pending = pendingRequests.get(requestId);

                if (!pending) {
                    console.warn(`No pending request found for ${requestId}`);
                    return;
                }

                clearTimeout(pending.timeout);
                pendingRequests.delete(requestId);

                pending.resolve(message.content);

                return;
            }

            if (message?.type === "custom") {
                setCustom(message.content, false, false, true);
            }

            if (message?.type === "compCodeChange") {
                setCompKey(message.content, false, false, true);
            }

            if (message?.type === "groupHydration") {
                hydrate(
                    message.data.compkey,
                    message.data.custom,
                    message.data.currentTeam,
                    message.data.prescout,
                    message.data.matchscout,
                    message.data.summary,
                    message.data.members,
                    message.data.invited,
                    message.data.id,
                );

                isHydrated = true;
                if (onHydratedCallback) {
                    onHydratedCallback();
                }
            }

            if (message?.type === "setAdmin") {
                setAdmin(message.content.id, message.content.isAdmin, false);
            }
            
            if (message?.type === "addTeam") {
                addTeam(
                    message.content.num,
                    message.content.name,
                    true,
                    false,
                    false,
                    message.content.code,
                    true,
                );
            }

            if (message?.type === "addTeams") {
                initTeamsAPI(getCompKey(), false);
            }

            if (message?.type === "deleteTeam") {
                deleteTeam(message.content.num, true, false, false, true);
            }

            if (message?.type === "updateTeamQuestion") {
                updateTeamQuestion(
                    message.content.tId,
                    message.content.qId,
                    message.content.v,
                    false,
                );
            }

            if (message?.type === "addMatches") {
                initMatchesAPI(getCompKey(), false);
            }

            if (message?.type === "updateScore") {
                updateScore(
                    message.content.k,
                    message.content.a,
                    message.content.q,
                    message.content.v,
                    false,
                    false,
                );
            }

            if (message?.type === "addMatch") {
                addMatchToStorage(
                    message.content.red1,
                    message.content.red2,
                    message.content.blue1,
                    message.content.blue2,
                    message.content.k,
                    true,
                    true,
                    false,
                );
            }

            if (message?.type === "deleteMatch") {
                deleteMatch(message.content.key, true, false);
            }

            if (message?.type === "addSection") {
                addSectionToStorage(
                    {
                        title: message.content.title,
                        headersize: message.content.hs,
                        questions: [],
                        index: message.content.index,
                    },
                    false,
                    message.content.id,
                );
            }

            if (message?.type === "deleteSection") {
                deleteSectionFromStorage(
                    message.content.del,
                    message.content.dq,
                    message.content.indexes,
                    message.content.target,
                    message.content.before,
                    true,
                );
            }

            if (message?.type === "updateSection") {
                updateSection(
                    message.content.id,
                    message.content.changes,
                    true,
                    false,
                );
            }

            if (message?.type === "updateSectionIndexes") {
                updateSectionIndexes(message.content.indexes, false, false);
            }

            if (message?.type === "addQuestion") {
                addQuestionToStorage(
                    true,
                    message.content.id,
                    message.content.sId,
                );
            }

            if (message?.type === "deleteQuestion") {
                deleteQuestion(message.content.id, true, false);
            }

            if (message?.type === "updateQuestion") {
                updateQuestion(
                    message.content.id,
                    message.content.changes,
                    true,
                    false,
                );
            }

            if (message?.type === "moveQuestion") {
                moveQuestion(
                    message.content[0],
                    message.content[1],
                    message.content[2],
                    message.content[3],
                    false,
                    false,
                );
            }

            if (message?.tyoe === "updateSummary") {
                updateSummary(message.content.changes, false);
            }

            if (message?.type === "addInvite") {
                addInvite(message.content, false, false, true);
            }

            if (message?.type === "deleteInvite") {
                deleteInvite(message.content, false, false, true);
            }

            if (message?.type === "deleteMember") {
                deleteMember(message.content, false, false, true);
            }

            if (message?.type === "addMember") {
                addMember(message.content, true, false);
            }

            if (message?.type === "deleteInviteForAdd") {
                deleteInvite(message.content, false, false, false);
            }

            if (message?.type === "updateNote") {
                updateNote(
                    message.content.k,
                    message.content.a,
                    message.content.v,
                    false,
                );
            }

            if (message?.type === "RATELIMITED") {
                const rawAction = message?.content ?? "messageTypes";

                const translatedAction = i18n.t(`messageTypes.${rawAction}`, {
                    defaultValue: rawAction,
                });

                errorToast(
                    i18n.t("ratelimited", { content: translatedAction }),
                    3000,
                );
            }
        } catch {
            console.log("WebSocket text message:", event.data);
        }
    };

    return socket;
}

export function disconnectFromSession() {
    isIntentionallyClosed = true;
    if (reconnectTimeout) {
        clearTimeout(reconnectTimeout);
        reconnectTimeout = null;
    }
    if (socket) {
        socket.close();
        socket = null;
    }
}

export function sendMessage(message: {
    type: string;
    content: any;
    requestId: string;
}): Promise<boolean> {
    if (!socket || socket.readyState !== WebSocket.OPEN) {
        throw new Error("WebSocket is not connected");
    }

    return new Promise<boolean>((resolve, reject) => {
        const timeout = setTimeout(() => {
            pendingRequests.delete(message.requestId);

            reject(new Error(`Request ${message.requestId} timed out`));
        }, 5000);

        pendingRequests.set(message.requestId, {
            resolve,
            reject,
            timeout,
        });

        socket!.send(JSON.stringify(message));
    });
}
