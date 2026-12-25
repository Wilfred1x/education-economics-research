import { ExternalLink, Github } from 'lucide-react'
import { REPO_URL } from '../constants'

export function AboutPage() {
  return (
    <div className="space-y-6 max-w-3xl">
      <div className="space-y-2">
        <h1 className="text-[30px] sm:text-[36px] font-bold text-[#E6E9EF] leading-tight">
          About the Author
        </h1>
        <p className="text-[16px] text-[#A3B0C2]">
          Independent empirical research published openly under the MIT license.
        </p>
      </div>

      <section className="rounded-xl bg-[#1C222B] border border-[#2D3543] p-6 sm:p-8 shadow-none space-y-5 text-[16px] text-[#C0CAD8] leading-relaxed">
        <div>
          <h2 className="text-[24px] font-bold text-[#E6E9EF]">Wilfred</h2>
          <p className="text-[15px] text-[#A3B0C2] mt-0.5">
            Student at Bunker Hill Community College · Massachusetts
          </p>
        </div>

        <p>
          This project started from a practical question relevant to community college students and policymakers across Massachusetts: how strongly is completing an associate degree associated with higher earnings and employment compared with stopping at “some college, no degree” or a high school diploma?
        </p>

        <div className="space-y-2">
          <h3 className="text-[18px] font-semibold text-[#E6E9EF]">Research Interests</h3>
          <ul className="list-disc pl-5 space-y-1 text-[15px]">
            <li>Economics of education and returns to postsecondary credentials</li>
            <li>Labor market outcomes, employment probability, and regional wage disparities</li>
            <li>Cost-of-living adjustments (Regional Price Parities) and purchasing power comparisons</li>
            <li>Reproducible empirical analysis using public U.S. Census and federal datasets</li>
          </ul>
        </div>

        <div className="space-y-2">
          <h3 className="text-[18px] font-semibold text-[#E6E9EF]">Individual Contributions</h3>
          <p className="text-[15px]">
            Wilfred is the sole author responsible for formulating the research question, designing the study scope, specifying the econometric models, verifying microdata outputs across Massachusetts, New England, and the 51-jurisdiction National Atlas, writing the working paper and policy briefs, and publishing this open-source research platform.
          </p>
        </div>

        <div className="space-y-2">
          <h3 className="text-[18px] font-semibold text-[#E6E9EF]">AI Tools Disclosure</h3>
          <p className="text-[15px]">
            AI tools were used to assist with code, documentation, and editorial revisions. Wilfred remains responsible for the research question, statistical verification, interpretation, and published findings.
          </p>
        </div>

        <div className="pt-2 border-t border-[#2D3543] flex flex-wrap items-center gap-4 text-[14px]">
          <a
            href="https://github.com/Wilfred1x"
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-[#243B55] hover:bg-[#2F4B6C] text-[#E6E9EF] font-medium transition-colors"
          >
            <Github className="w-4 h-4" aria-hidden="true" />
            GitHub: Wilfred1x
          </a>
          <a
            href={REPO_URL}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1.5 text-[#4FC3B9] hover:underline font-medium"
          >
            View Repository
            <ExternalLink className="w-3.5 h-3.5" aria-hidden="true" />
          </a>
        </div>
      </section>
    </div>
  )
}
