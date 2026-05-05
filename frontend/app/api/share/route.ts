// POST /api/share
// Creates or updates a shared result record in Supabase.
// Called after analysis completes to persist results under a unique share_code.
import { NextRequest, NextResponse } from "next/server";
import { createClient } from "@supabase/supabase-js";

// Service role key bypasses Row Level Security — safe here since this runs server-side only
const supabase = createClient(
  process.env.SUPABASE_URL!,
  process.env.SUPABASE_SECRET_KEY!
);

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();

    const { share_code, results, input_text, owner_uid } = body;

    if (!share_code || !results) {
      return NextResponse.json(
        { error: "share_code and results are required" },
        { status: 400 }
      );
    }

    // Upsert so re-analysing the same rid updates the record rather than erroring
    const { data, error } = await supabase
      .from("results_sharing")
      .upsert(
        [
          {
            share_code,
            results,
            input_text,
            owner_uid,
          },
        ],
        { onConflict: "share_code" } // share_code is the unique key
      )
      .select()
      .maybeSingle();

    if (error || !data) {
      return NextResponse.json(
        { error: error?.message ?? "Failed to save share" },
        { status: 500 }
      );
    }

    return NextResponse.json({ data });
  } catch (err: unknown) {
    console.error("POST /api/share failed:", err);
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Internal server error" },
      { status: 500 }
    );
  }
}