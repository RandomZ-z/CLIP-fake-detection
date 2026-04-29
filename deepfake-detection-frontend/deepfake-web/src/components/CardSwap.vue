<template>
  <div ref="containerRef" class="card-swap-container" :style="{ width, height }">
    <div
      v-for="(child, i) in children"
      :key="i"
      ref="cardRefs"
      class="card"
      :class="child.customClass"
      :style="{ width, height, ...child.style }"
      @click="handleClick(i, $event)"
    >
      <slot :name="`card-${i}`">{{ child }}</slot>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'
import gsap from 'gsap'

interface CardProps {
  customClass?: string
  style?: Record<string, any>
  [key: string]: any
}

interface Props {
  width?: number | string
  height?: number | string
  cardDistance?: number
  verticalDistance?: number
  delay?: number
  pauseOnHover?: boolean
  onCardClick?: (idx: number) => void
  skewAmount?: number
  easing?: 'elastic' | 'linear'
  children?: CardProps[]
}

const props = withDefaults(defineProps<Props>(), {
  width: 500,
  height: 400,
  cardDistance: 60,
  verticalDistance: 70,
  delay: 5000,
  pauseOnHover: false,
  skewAmount: 6,
  easing: 'elastic',
  children: () => []
})

const containerRef = ref<HTMLElement | null>(null)
const cardRefs = ref<HTMLElement[]>([])
const order = ref<number[]>([])
const tlRef = ref<gsap.core.Timeline | null>(null)
const intervalRef = ref<number | null>(null)

const config = computed(() => {
  if (props.easing === 'elastic') {
    return {
      ease: 'elastic.out(0.6,0.9)',
      durDrop: 2,
      durMove: 2,
      durReturn: 2,
      promoteOverlap: 0.9,
      returnDelay: 0.05
    }
  }
  return {
    ease: 'power1.inOut',
    durDrop: 0.8,
    durMove: 0.8,
    durReturn: 0.8,
    promoteOverlap: 0.45,
    returnDelay: 0.2
  }
})

const makeSlot = (i: number, distX: number, distY: number, total: number) => ({
  x: i * distX,
  y: -i * distY,
  z: -i * distX * 1.5,
  zIndex: total - i
})

const placeNow = (el: HTMLElement, slot: ReturnType<typeof makeSlot>, skew: number) => {
  gsap.set(el, {
    x: slot.x,
    y: slot.y,
    z: slot.z,
    xPercent: -50,
    yPercent: -50,
    skewY: skew,
    transformOrigin: 'center center',
    zIndex: slot.zIndex,
    force3D: true
  })
}

const swap = () => {
  if (order.value.length < 2) return

  const [front, ...rest] = order.value
  const elFront = cardRefs.value[front]
  if (!elFront) return

  const tl = gsap.timeline()
  tlRef.value = tl

  tl.to(elFront, {
    y: '+=500',
    duration: config.value.durDrop,
    ease: config.value.ease
  })

  tl.addLabel('promote', `-=${config.value.durDrop * config.value.promoteOverlap}`)
  rest.forEach((idx, i) => {
    const el = cardRefs.value[idx]
    if (!el) return
    const slot = makeSlot(i, props.cardDistance, props.verticalDistance, cardRefs.value.length)
    tl.set(el, { zIndex: slot.zIndex }, 'promote')
    tl.to(
      el,
      {
        x: slot.x,
        y: slot.y,
        z: slot.z,
        duration: config.value.durMove,
        ease: config.value.ease
      },
      `promote+=${i * 0.15}`
    )
  })

  const backSlot = makeSlot(cardRefs.value.length - 1, props.cardDistance, props.verticalDistance, cardRefs.value.length)
  tl.addLabel('return', `promote+=${config.value.durMove * config.value.returnDelay}`)
  tl.call(
    () => {
      gsap.set(elFront, { zIndex: backSlot.zIndex })
    },
    undefined,
    'return'
  )
  tl.to(
    elFront,
    {
      x: backSlot.x,
      y: backSlot.y,
      z: backSlot.z,
      duration: config.value.durReturn,
      ease: config.value.ease
    },
    'return'
  )

  tl.call(() => {
    order.value = [...rest, front]
  })
}

const handleClick = (idx: number, e: MouseEvent) => {
  props.onCardClick?.(idx)
}

onMounted(() => {
  const total = cardRefs.value.length
  order.value = Array.from({ length: total }, (_, i) => i)

  cardRefs.value.forEach((r, i) => {
    if (r) {
      placeNow(r, makeSlot(i, props.cardDistance, props.verticalDistance, total), props.skewAmount)
    }
  })

  swap()
  intervalRef.value = window.setInterval(swap, props.delay)

  if (props.pauseOnHover && containerRef.value) {
    const pause = () => {
      tlRef.value?.pause()
      if (intervalRef.value) clearInterval(intervalRef.value)
    }
    const resume = () => {
      tlRef.value?.play()
      intervalRef.value = window.setInterval(swap, props.delay)
    }
    containerRef.value.addEventListener('mouseenter', pause)
    containerRef.value.addEventListener('mouseleave', resume)
  }
})

onUnmounted(() => {
  if (intervalRef.value) clearInterval(intervalRef.value)
})
</script>

<style scoped lang="scss">
.card-swap-container {
  position: relative;
  perspective: 900px;
  overflow: visible;
}

.card {
  position: absolute;
  top: 50%;
  left: 50%;
  border-radius: 22px;
  transform-style: preserve-3d;
  will-change: transform;
  backface-visibility: hidden;
  -webkit-backface-visibility: hidden;
}
</style>
