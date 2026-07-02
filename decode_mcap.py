import math
import sys
import numpy as np
from mcap_protobuf.decoder import DecoderFactory
from mcap.reader import make_reader
from cloud import protoCloudToNumpy


def decodeImage(data):
    print("image: ", proto_msg.width, "x", proto_msg.height, "type: ", proto_msg.type) 
    # JPEG
    if(proto_msg.type == 10):
        # Convert the bytes into a NumPy uint8 array
        nparr = np.frombuffer(proto_msg.data, np.uint8)
        
        # Decode the array into an image (OpenCV format)
        import cv2
        img = None
        if proto_msg.channels == 3 or proto_msg.channels == 4:
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        elif proto_msg.channels == 1:
            img = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)
        else:
            raise TypeError("Unsupported channels: ", proto_msg.channels)

        # debug viz
        # cv2.imshow(channel.topic, img)
        # cv2.waitKey(1)   
    else:
        raise TypeError("Unsupported image type: ", proto_msg.type)

def decodeCloud(data):
    points = protoCloudToNumpy(data)
    print("Pointcloud: ", np.shape(points))

    # debug viz
    # import open3d as o3d
    # pcd = o3d.geometry.PointCloud()
    # pcd.points = o3d.utility.Vector3dVector(points[:, :3])
    # o3d.visualization.draw_geometries([pcd])
    
def decodeBoundingBox3D(topic,data):
    
    print(f" topic: {topic}")
    if not hasattr(data, 'data') or len(data.data) == 0:
        print("No Bounding box")
        return

    for i, box in enumerate(data.data):
       
        class_id = box.classId
        size = box.size
        p_x = box.pose.position.x
        p_y = box.pose.position.y
        p_z = box.pose.position.z
        
        q_x = box.pose.orientation.x
        q_y = box.pose.orientation.y
        q_z = box.pose.orientation.z
        q_w = box.pose.orientation.w
    
        sinr_cosp = 2 * (q_w * q_x + q_y * q_z)
        cosr_cosp = 1 - 2 * (q_x * q_x + q_y * q_y)
        roll = math.atan2(sinr_cosp, cosr_cosp)


        sinp = 2 * (q_w * q_y - q_z * q_x)
        if abs(sinp) >= 1:
            pitch = math.copysign(math.pi / 2, sinp)
        else:
            pitch = math.asin(sinp)

        siny_cosp = 2 * (q_w * q_z + q_x * q_y)
        cosy_cosp = 1 - 2 * (q_y * q_y + q_z * q_z)
        yaw = math.atan2(siny_cosp, cosy_cosp)

        roll_deg = math.degrees(roll)
        pitch_deg = math.degrees(pitch)
        yaw_deg = math.degrees(yaw)

        print(f"  Box [{i}] -> Class ID: {class_id} | Size: {size} | Pos(xyz): ({p_x:.2f}, {p_y:.2f}, {p_z:.2f}) | RPY(deg): ({roll_deg:.1f}, {pitch_deg:.1f}, {yaw_deg:.1f})")

def decodeImu(data):
    
        a = data.linearAcceleration
        w = data.angularVelocity
      
        print(f"  Accel (xyz): ({a})")
        print(f"  Gyro  (xyz): ({w})")
  

def decodeOdometry( data):    

        p_x = data.pose.position.x
        p_y = data.pose.position.y
        p_z = data.pose.position.z
        v_x = data.twist.linear.x
        
        print(f"  Position (xyz): ({p_x:.2f}, {p_y:.2f}, {p_z:.2f}) | Vel (x): {v_x:.2f}")

def decodeCarState( data):

        speed = data.speed
        steer_angle = data.steerAngle
        wheel_angle = data.wheelAngle
        
        throttle = data.throttle
        brake = data.brakePressure
        rpm = data.rpm
        gear = data.gear
        
        engine_temp = data.engineTemperature
        battery = data.batteryVoltage
        fuel = data.fuelLevel

        print(f"  Drive   -> Speed: {speed:.2f} | Steer: {steer_angle:.2f} | Wheel: {wheel_angle:.2f}")
        print(f"  Pedals  -> Throttle: {throttle:.2f} | Brake: {brake:.2f} | Gear: {gear} | RPM: {rpm}")
        print(f"  Status  -> Temp: {engine_temp:.1f}°C | Battery: {battery:.1f}V | Fuel: {fuel:.2f}")
       
def decodeFerrariOvertake(data):
    v_ego = data.v_ego
    ax_ego = data.ax_ego
    speed_limit = data.speed_limit
    throttle = data.driver_throttle
    brake = data.driver_brake
    steer = data.driver_steering
    
    print(f"  Ego State -> v_ego: {v_ego:.2f} | ax_ego: {ax_ego:.2f} | Limit: {speed_limit:.2f}")
    print(f"  Driver    -> Throttle: {throttle:.2f} | Brake: {brake:.2f} | Steer: {steer:.2f}")
    print(f"  O2 Target -> v_o2: {data.v_o2:.2f} | dist_ego_o2: {data.dist_ego_o2:.2f}")
    
    if hasattr(data, 'target_valid_flag_vec'):
        total_targets = len(data.target_valid_flag_vec)
        
        for i, is_valid in enumerate(data.target_valid_flag_vec):
            if is_valid == 1:
                t_id = data.target_ID_vec[i]
                t_dist = data.target_dist_vec[i]
                t_vel = data.target_vel_vec[i]
                t_xy = data.target_rel_xy_vec[i]
                t_length = data.target_lenght_vec[i]
                print(f"    Target ID: {t_id:.0f} | Dist: {t_dist:.2f} | Vel: {t_vel:.2f} | Rel XY: ({t_xy.x:.2f}, {t_xy.y:.2f}) | Length: ({t_length:.2f}m)")


if __name__ == "__main__":
    img = None
    with open(sys.argv[1], "rb") as f:
        reader = make_reader(f, decoder_factories=[DecoderFactory()])
        for schema, channel, message, proto_msg in reader.iter_decoded_messages():
            print(f"msg {channel.topic} {schema.name} [{message.log_time}]")
            if(schema.name == "proto.tk.msg.Image"):
                decodeImage(proto_msg)
            elif(schema.name == "proto.tk.msg.Cloud"):
                decodeCloud(proto_msg)
            elif(schema.name == "proto.tk.msg.BoundingBox3DVector"):
                decodeBoundingBox3D(channel.topic, proto_msg)
            elif(schema.name == "proto.tk.msg.Imu"):
                decodeImu(proto_msg)
            elif(schema.name == "proto.tk.msg.Odometry"):
                decodeOdometry(proto_msg)
            elif(schema.name == "proto.tk.msg.CarState"):
                decodeCarState(proto_msg)
            elif(schema.name == "proto.tk.msg.FerrariOvertake"):
                decodeFerrariOvertake(proto_msg)
