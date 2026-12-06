import { AmbientLight, Camera, DirectionalLight, Matrix4, Mesh, MeshLambertMaterial, Scene, WebGLRenderer } from 'three'
import { MercatorCoordinate } from 'maplibre-gl'
import type { CustomLayerInterface } from 'maplibre-gl'
import { createArchitecturalGeometry } from './architecturalGeometry'

export function createArchitecturalLayer(features: GeoJSON.Feature[]): CustomLayerInterface {
  const origin = MercatorCoordinate.fromLngLat([79.0882, 21.1458])
  const scale = origin.meterInMercatorCoordinateUnits()
  const transform = new Matrix4().makeTranslation(origin.x, origin.y, origin.z).scale(
    // East, north, up to Mercator east, south, up.
    { x: scale, y: -scale, z: scale } as import('three').Vector3
  )
  const scene = new Scene()
  const camera = new Camera()
  const roof = new MeshLambertMaterial({color: 0xe1ded5})
  const walls = new MeshLambertMaterial({color: 0xc4d0d3})
  const meshes: Mesh[] = []
  let renderer: WebGLRenderer | undefined
  scene.add(new AmbientLight(0xffffff, 1.4))
  const sun = new DirectionalLight(0xfff2dd, 2)
  sun.position.set(-100, -150, 250)
  scene.add(sun)
  return {
    id: 'architectural-three-preview',
    type: 'custom',
    renderingMode: '3d',
    onAdd(map, gl) {
      renderer = new WebGLRenderer({canvas: map.getCanvas(), context: gl as WebGL2RenderingContext})
      renderer.autoClear = false
      for (const f of features.slice(0, 600)) {
        const height = Number(f.properties?.height)
        const polygons = f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.type === 'MultiPolygon' ? f.geometry.coordinates : []
        for (const polygon of polygons) {
          if (meshes.length >= 600) break
          const geometry = createArchitecturalGeometry(polygon, origin, height)
          if (!geometry) continue
          const mesh = new Mesh(geometry, [roof, walls])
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
      walls.dispose()
      renderer?.dispose()
      renderer = undefined
    },
  }
}
