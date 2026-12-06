import { AmbientLight, BufferGeometry, Camera, CanvasTexture, DirectionalLight, Matrix4, Mesh, MeshLambertMaterial, RepeatWrapping, Scene, SRGBColorSpace, Vector3, WebGLRenderer } from 'three'
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js'
import { MercatorCoordinate } from 'maplibre-gl'
import type { CustomLayerInterface } from 'maplibre-gl'
import { createArchitecturalGeometry } from './architecturalGeometry'

export function createArchitecturalLayer(features: GeoJSON.Feature[], lighting: 'day' | 'warm' | 'soft' | 'solar' = 'day', solar = {elevation: 45, azimuth: 135}): CustomLayerInterface {
  const origin = MercatorCoordinate.fromLngLat([79.0882, 21.1458])
  const scale = origin.meterInMercatorCoordinateUnits()
  const transform = new Matrix4().makeTranslation(origin.x, origin.y, origin.z).scale(
    // East, north, up to Mercator east, south, up.
    new Vector3(scale, -scale, scale)
  )
  const scene = new Scene()
  const camera = new Camera()
  const roof = new MeshLambertMaterial({color: 0xe1ded5})
  const textures: CanvasTexture[] = []
  const walls = [
    {wall:'#e6dfd1',glass:'#668b9c',columns:2},
    {wall:'#d5d9d6',glass:'#456b80',columns:3},
    {wall:'#bac5ca',glass:'#355d76',columns:4},
  ].map(style => {
    const canvas = document.createElement('canvas')
    canvas.width = 256
    canvas.height = 256
    const ctx = canvas.getContext('2d')
    if (!ctx) return new MeshLambertMaterial({color:style.wall})
    ctx.fillStyle = style.wall
    ctx.fillRect(0,0,256,256)
    const bay = 256/style.columns
    for (let x=0;x<256;x+=bay) {
      ctx.fillStyle='#a6adae'
      ctx.fillRect(x+5,16,bay-10,210)
      const glass=ctx.createLinearGradient(x,16,x+bay,226)
      glass.addColorStop(0,'#b7d0dc')
      glass.addColorStop(0.45,style.glass)
      glass.addColorStop(1,'#294858')
      ctx.fillStyle=glass
      ctx.fillRect(x+9,20,bay-18,202)
      ctx.fillStyle='#d5d9d7'
      ctx.fillRect(x+bay/2,20,2,202)
      ctx.fillRect(x+5,226,bay-10,4)
    }
    const texture = new CanvasTexture(canvas)
    texture.colorSpace = SRGBColorSpace
    texture.wrapS = texture.wrapT = RepeatWrapping
    texture.repeat.set(1/8,1/3.2)
    textures.push(texture)
    return new MeshLambertMaterial({map:texture})
  })
  const meshes: Mesh[] = []
  let renderer: WebGLRenderer | undefined
  const elevation = (lighting === 'solar' ? Math.max(0, solar.elevation) : 45) * Math.PI / 180
  const azimuth = (lighting === 'solar' ? solar.azimuth : 135) * Math.PI / 180
  const night = lighting === 'solar' && solar.elevation <= 0
  scene.add(new AmbientLight(night ? 0xa5b8db : 0xffffff, night ? 0.65 : lighting === 'soft' ? 1.5 : 0.85))
  const sun = new DirectionalLight(lighting === 'warm' ? 0xffd0a0 : 0xfff2dd, night ? 0 : lighting === 'soft' ? 0.5 : 1.8 * Math.sin(elevation))
  sun.position.set(Math.sin(azimuth)*Math.cos(elevation), Math.cos(azimuth)*Math.cos(elevation), Math.sin(elevation)).multiplyScalar(250)
  scene.add(sun)
  return {
    id: 'architectural-three-preview',
    type: 'custom',
    renderingMode: '3d',
    onAdd(map, gl) {
      renderer = new WebGLRenderer({canvas: map.getCanvas(), context: gl as WebGL2RenderingContext})
      renderer.autoClear = false
      const batches: BufferGeometry[][] = [[], [], []]
      let count = 0
      for (const f of features.slice(0, 1800)) {
        const height = Number(f.properties?.height)
        const polygons = f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.type === 'MultiPolygon' ? f.geometry.coordinates : []
        for (const polygon of polygons) {
          if (count >= 1800) break
          const geometry = createArchitecturalGeometry(polygon, origin, height)
          if (!geometry) continue
          batches[height < 15 ? 0 : height < 35 ? 1 : 2].push(geometry)
          count++
        }
      }
      // Merge in bounded chunks, separating cap and wall groups to avoid
      // retaining one draw call per original extrusion group.
      for (let family = 0; family < batches.length; family++) {
        const batch = batches[family]
        for (let offset = 0; offset < batch.length; offset += 64) {
          const chunk = batch.slice(offset, offset + 64)
          const merged = mergeGeometries(chunk, false)
          if (!merged) {
            for (const geometry of chunk) {
              const mesh = new Mesh(geometry, [roof, walls[family]])
              meshes.push(mesh)
              scene.add(mesh)
            }
            continue
          }
          // Reorder merged non-indexed triangles by material using an index buffer.
          const caps: number[] = []
          const sides: number[] = []
          let base = 0
          for (const geometry of chunk) {
            for (const group of geometry.groups) {
              const target = group.materialIndex === 0 ? caps : sides
              for (let i = group.start; i < group.start + group.count; i++) target.push(base + i)
            }
            base += geometry.getAttribute('position').count
            geometry.dispose()
          }
          merged.setIndex(caps.concat(sides))
          merged.clearGroups()
          merged.addGroup(0, caps.length, 0)
          merged.addGroup(caps.length, sides.length, 1)
          merged.computeBoundingSphere()
          const mesh = new Mesh(merged, [roof, walls[family]])
          meshes.push(mesh)
          scene.add(mesh)
        }
      }
    },
    render(_gl, args) {
      if (!renderer) return
      camera.projectionMatrix.fromArray(args.defaultProjectionData.mainMatrix).multiply(transform)
      camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert()
      renderer.resetState()
      renderer.render(scene, camera)
      renderer.resetState()
    },
    onRemove() {
      for (const mesh of meshes) {
        scene.remove(mesh)
        mesh.geometry.dispose()
      }
      meshes.length = 0
      roof.dispose()
      walls.forEach(material => material.dispose())
      textures.forEach(texture => texture.dispose())
      renderer?.dispose()
      renderer = undefined
    },
  }
}
