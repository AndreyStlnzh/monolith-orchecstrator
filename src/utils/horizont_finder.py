"""
Модуль подсчета матрицы трансформации облака
Не взаимодействует напрямую с потоком данных (камера → сегментация → объем),
поэтому не является компонентом, а лишь инструментом.
"""
import numpy as np
import open3d as o3d


def find_pc_transformation(
    point_cloud: np.ndarray,
) -> np.ndarray:
    """
    Функция вычисления матрицы транформации облака для его выравнивания 
    по горизонту и обрезке по зоне интереса. 
    Должен принимать облако пустого стола, без объектов на нем.
    Возвращает матрицу трансформации (4x4).
    """
    
    pc_o3d = o3d.geometry.PointCloud()
    pc_o3d.points = o3d.utility.Vector3dVector(point_cloud)

    ### Переместить эту логику в отдельную функцию
    plane_model, normal = find_plane_normal(pc_o3d)
    rotation_matrix = rotation_matrix_from_vectors((0,0,1), normal)

    transformation = np.eye(4, dtype=float)
    transformation[:3,:3] = rotation_matrix.T
    transformation[:3,3] = np.array([0, 0, plane_model[3]])
    ###
    current_horizont = transformation

    return current_horizont

def find_plane_normal(
    point_cloud: o3d.geometry.PointCloud
):
    # нормали считать требуется только для красоты рендера. 
    # point_cloud.estimate_normals(fast_normal_computation=False)

    plane_model, _ = point_cloud.segment_plane(distance_threshold=0.1,
                                        ransac_n=3,
                                        num_iterations=1000)
    normal = np.array(plane_model[:3])
    return plane_model, normal


def rotation_matrix_from_vectors(
    destination_vec: tuple,                
    normal: tuple, 
) -> np.ndarray:
    """ Find the rotation matrix that aligns vec1 to vec2
    :param destination_vec: A 3d "destination" vector (z axis)
    :param normal: A 3d normal vector
    :return mat: A transform matrix (3x3) which when applied to vec1, aligns it with vec2.
    """
    a, b = (destination_vec / np.linalg.norm(destination_vec)).reshape(3), \
            (normal / np.linalg.norm(normal)).reshape(3)

    v = np.cross(a, b)
    c = np.dot(a, b)
    s = np.linalg.norm(v)
    kmat = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    rotation_matrix = np.eye(3) + kmat + kmat.dot(kmat) * ((1 - c) / (s ** 2))

    return rotation_matrix
