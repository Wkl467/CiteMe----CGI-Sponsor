import * as React from "react"
import { RetroGrid } from "@/components/ui/retro-grid"
import ResultClient from "./ResultClient"

// 模拟数据类型
interface AssertionDetail {
  id: string
  text: string
  confidenceScore: number
  sources: string[]
  explanation: string
  evidence: string
}

interface SentenceSegment {
  text: string
  isAssertion?: boolean
  confidenceScore?: number
  assertionId?: string
}

interface ResultData {
  totalScore: number
  segments: SentenceSegment[]
  assertionDetails: AssertionDetail[]
}

// 模拟获取数据的函数
async function getResultData(): Promise<ResultData> {
  // 这里应该是实际的 API 调用，可以使用 rid 参数
  // 示例数据
  return {
    totalScore: 82.5,
    segments: [
      { text: "The study shows that " },
      { text: "climate change is accelerating", isAssertion: true, confidenceScore: 95, assertionId: "assertion-1" },
      { text: " and " },
      { text: "sea levels are rising at unprecedented rates", isAssertion: true, confidenceScore: 88, assertionId: "assertion-2" },
      { text: ". Researchers found that " },
      { text: "global temperatures have increased by 1.2°C", isAssertion: true, confidenceScore: 92, assertionId: "assertion-3" },
      { text: " since pre-industrial times. The data suggests " },
      { text: "urgent action is needed", isAssertion: true, confidenceScore: 75, assertionId: "assertion-4" },
      { text: " to prevent further environmental damage. " },
      { text: "Renewable energy adoption could reduce emissions by 40%", isAssertion: true, confidenceScore: 68, assertionId: "assertion-5" },
      { text: " within the next decade." },
    ],
    assertionDetails: [
      {
        id: "assertion-1",
        text: "climate change is accelerating",
        confidenceScore: 95,
        sources: [
          "IPCC Sixth Assessment Report (2021)",
          "Nature Climate Change, Vol. 11 (2021)"
        ],
        explanation: "This statement receives a high confidence score due to overwhelming scientific consensus and multiple peer-reviewed studies confirming accelerated climate change patterns.",
        evidence: "Multiple satellite measurements and ground stations confirm warming trends exceeding previous models."
      },
      {
        id: "assertion-2",
        text: "sea levels are rising at unprecedented rates",
        confidenceScore: 88,
        sources: [
          "NASA Sea Level Change Portal (2023)",
          "Journal of Geophysical Research (2022)"
        ],
        explanation: "Strong evidence from satellite altimetry and tide gauge data supports this claim. The rate of sea level rise has accelerated over the past two decades.",
        evidence: "Current rate of ~3.4mm/year is significantly higher than the 20th century average of 1.7mm/year."
      },
      {
        id: "assertion-3",
        text: "global temperatures have increased by 1.2°C",
        confidenceScore: 92,
        sources: [
          "WMO State of Global Climate Report (2022)",
          "NASA GISS Surface Temperature Analysis"
        ],
        explanation: "This is a well-documented fact based on comprehensive global temperature records. The 1.2°C figure is widely cited in scientific literature.",
        evidence: "Multiple independent datasets (NASA, NOAA, Hadley Centre) confirm this temperature increase since 1850-1900."
      },
      {
        id: "assertion-4",
        text: "urgent action is needed",
        confidenceScore: 75,
        sources: [
          "IPCC Special Report on 1.5°C (2018)",
          "UN Climate Action Summit (2019)"
        ],
        explanation: "This is a policy recommendation based on scientific evidence. The moderate score reflects that while scientifically supported, it involves value judgments about urgency and action.",
        evidence: "Scientific consensus indicates that limiting warming requires immediate emission reductions, but 'urgency' is subjective."
      },
      {
        id: "assertion-5",
        text: "Renewable energy adoption could reduce emissions by 40%",
        confidenceScore: 68,
        sources: [
          "International Energy Agency World Energy Outlook (2022)",
          "Nature Energy, Vol. 7 (2022)"
        ],
        explanation: "This projection is based on modeling scenarios with various assumptions. The lower score reflects uncertainty in adoption rates and technological development.",
        evidence: "IEA scenarios show 35-45% reduction potential, depending on policy implementation and technology advancement."
      }
    ]
  }
}

export default async function Page({
  params,
}: {
  params: Promise<{ rid: string }>
}) {
  const { rid } = await params
  const data = await getResultData()

  return (
    <div className="relative min-h-screen w-full bg-linear-to-br from-green-50 via-emerald-50 to-teal-50 dark:from-slate-950 dark:via-slate-900 dark:to-green-950">
      {/* 固定背景网格效果 */}
      <div className="fixed inset-0 z-0">
        <RetroGrid className="opacity-30" />
      </div>
      
      <ResultClient rid={rid} data={data} />
    </div>
  )
}
