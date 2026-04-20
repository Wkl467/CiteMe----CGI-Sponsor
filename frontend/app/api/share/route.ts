import { NextRequest, NextResponse } from "next/server";
import { createClient } from "@supabase/supabase-js";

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
        { onConflict: "share_code" }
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