import Link from "next/link";

export default function Home() {
    return (
        <main className="min-h-screen bg-zinc-950 text-white">

            <header className="border-b border-zinc-800 px-6 py-4">
                <h1 className="text-2xl font-bold text-blue-400">
                    AlgoSense
                </h1>
            </header>

            <section className="flex flex-col items-center justify-center py-32 px-6">

                <h2 className="text-5xl font-bold text-center">
                    Your Personal AI Coding Coach
                </h2>

                <p className="mt-4 text-zinc-400 text-lg text-center">
                    Learn algorithms. Improve problem-solving.
                    Get intelligent hints.
                </p>

                <Link
                    href="/practice"
                    className="mt-8 rounded-lg bg-blue-600 px-6 py-3 font-semibold hover:bg-blue-700"
                >
                    Start Practicing
                </Link>

            </section>

        </main>
    );
}