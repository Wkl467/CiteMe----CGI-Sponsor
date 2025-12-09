import { RetroGrid } from "@/components/ui/retro-grid";
import ResultClient from "./ResultClient";


const BASE_URL = "https://82bc39d8-62ed-4f2b-a750-7742cdb88ec3.mock.pstmn.io";


async function fetchStatus(jobId: string) {
  const res = await fetch(`${BASE_URL}/fact-check-jobs/${jobId}/status`, {
    next: { revalidate: 0 }
  });

  if (!res.ok) throw new Error("Failed to fetch job status");
  return res.json();
}


async function fetchResult(jobId: string) {
  const res = await fetch(`${BASE_URL}/fact-check-jobs/${jobId}/result`, {
    next: { revalidate: 0 }
  });

  if (!res.ok) throw new Error("Failed to fetch job result");
  return res.json();
}

async function getFactCheckData(jobId: string) {
  
  let statusData = await fetchStatus(jobId);
  let status = statusData?.data?.status;

  
  while (status !== "completed") {
    console.log("Status:", status);

    await new Promise((resolve) => setTimeout(resolve, 1500)); // wait 1.5 seconds

    statusData = await fetchStatus(jobId);
    status = statusData?.data?.status;
  }

 
  const resultData = await fetchResult(jobId);

  return resultData.data;  
}

export default async function Page({ params }: { params: { rid: string } }) {
  const jobId = params.rid;

  
  const data = await getFactCheckData(jobId);

  return (
    <div className="relative min-h-screen w-full bg-linear-to-br from-green-50 via-emerald-50 to-teal-50 dark:from-slate-950 dark:via-slate-900 dark:to-green-950">
      <div className="fixed inset-0 z-0">
        <RetroGrid className="opacity-30" />
      </div>

      {/* Pass REAL API result to ResultClient */}
      <ResultClient rid={jobId} data={data} />
    </div>
  );
}
