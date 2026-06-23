import { useChatStore } from "@/stores/chat"
import avatarSpeaking from "@/assets/avatar-speaking.png"
import avatarIdle from "@/assets/avatar-idle.png"

export function DigitalHuman({ visible = false }: { visible?: boolean }) {
  const isPlaying = useChatStore((s) => s.isPlaying)

  return (
    <div className="absolute inset-0 pointer-events-none flex items-center justify-center overflow-hidden">
      <img
        src={isPlaying ? avatarSpeaking : avatarIdle}
        alt="数字人"
        className={`max-w-full max-h-full object-contain select-none transition-opacity duration-500 ${
          visible ? "opacity-100" : "opacity-[0.06]"
        }`}
      />
    </div>
  )
}
