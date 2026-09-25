import math
import sys
import numpy as np
import cv2
from mcap_protobuf.decoder import DecoderFactory
from mcap.reader import make_reader

def decodeImage(proto_msg):
    # Changed parameter name from 'data' to 'proto_msg' to fix scope issue
    # print("image: ", proto_msg.width, "x", proto_msg.height, "type: ", proto_msg.type) 
    
    # JPEG
    if proto_msg.type == 10:
        # Convert the bytes into a NumPy uint8 array
        nparr = np.frombuffer(proto_msg.data, np.uint8)
        
        # Decode the array into an image (OpenCV format)
        img = None
        if proto_msg.channels == 3 or proto_msg.channels == 4:
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        elif proto_msg.channels == 1:
            img = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)
        else:
            raise TypeError("Unsupported channels: ", proto_msg.channels)

        return img
    else:
        raise TypeError("Unsupported image type: ", proto_msg.type)
        
if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python script.py <mcap_file> <topic_name> [output_file.mp4]")
        sys.exit(1)

    mcap_file = sys.argv[1]
    topic_name = sys.argv[2]
    
    # Allow passing an output filename, default to output.mp4
    output_file = sys.argv[3] if len(sys.argv) > 3 else "output.mp4"
    
    video_writer = None
    fps = 30.0  # Set your desired framerate here

    with open(mcap_file, "rb") as f:
        reader = make_reader(f, decoder_factories=[DecoderFactory()])
        for schema, channel, message, proto_msg in reader.iter_decoded_messages():
            
            if schema.name == "proto.tk.msg.Image" and channel.topic == topic_name:
                img = decodeImage(proto_msg)
                
                if img is not None:
                    # Initialize the VideoWriter once we have our first frame's dimensions
                    if video_writer is None:
                        height, width = img.shape[:2]
                        # 'mp4v' is the standard codec for .mp4 files in OpenCV
                        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                        is_color = (len(img.shape) == 3)
                        
                        video_writer = cv2.VideoWriter(
                            output_file, 
                            fourcc, 
                            fps, 
                            (width, height), 
                            isColor=is_color
                        )
                    
                    # Write the current frame to the MP4 file
                    video_writer.write(img)

    # Clean up and safely close the video file
    if video_writer is not None:
        video_writer.release()
        print(f"Successfully wrote video to {output_file}")
    else:
        print("No frames were found/decoded. Video not created.")