import {RetroGrid} from "@/components/ui/retro-grid";
import {Textarea} from "@/components/ui/textarea";
import {Icon} from "@iconify/react";
import {GradedText} from "@/components/ui/graded-text";

export default function Home() {
    return (<>
        <div className="relative h-[700px] w-full overflow-hidden">
            <RetroGrid className='absolute h-[750px]'/>
            <div className="h-full flex items-center justify-center w-full">
                <div className="text-center max-w-[800px] relative pb-[100px] m-5">
                    <GradedText grade={100} className="text-6xl font-extrabold">
                        Cite Me
                    </GradedText>
                    <div className="text-lg my-5">
                        Here should be a small description of the app that explains its purpose and functionality. And it should be as long as these sentences to fill the space properly.
                    </div>

                    <div className="my-5 absolute w-full h-auto transition-all">
                        <Textarea placeholder="Type the information here to check the truth..."
                                  className="overflow-y-auto placeholder:text-gray-500 transition-all min-h-[80px] max-h-[200px] h-auto w-full border-0 bg-gray-400/20 backdrop-blur-xs p-2 pl-4 resize-none focus:min-h-[200px] rounded-[20px]"/>

                        <div
                            className="absolute bottom-[0px] right-[0px] m-1 rounded-full bg-green-400 h-[40px] w-[40px] flex items-center justify-center cursor-pointer hover:bg-green-500 transition text-white hover:rotate-360">
                            <Icon icon="material-symbols:check-rounded" width="24" height="24" />

                        </div>
                    </div>
                </div>
            </div>

        </div>
        <div className="relative h-[700px] w-full overflow-hidden bg-green-400">
        </div>
    </>)
}