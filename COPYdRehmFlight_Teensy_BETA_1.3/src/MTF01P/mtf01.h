#pragma once

#include <stdint.h>
#include <stdbool.h>
#include <string.h>

#define MICOLINK_MSG_HEAD            0xEF
#define MICOLINK_MAX_PAYLOAD_LEN     64
#define MICOLINK_MAX_LEN             MICOLINK_MAX_PAYLOAD_LEN + 7

/*
    Message ID definitions
*/
enum
{
    MICOLINK_MSG_ID_RANGE_SENSOR = 0x51,     // Range sensor
};

/*
    Message structure definition
*/
typedef struct
{
    uint8_t head;                      
    uint8_t dev_id;                          
    uint8_t sys_id;						
    uint8_t msg_id;                        
    uint8_t seq;                          
    uint8_t len;                               
    uint8_t payload[MICOLINK_MAX_PAYLOAD_LEN]; 
    uint8_t checksum;                          

    uint8_t status;                           
    uint8_t payload_cnt;                       
} MICOLINK_MSG_t;

/*
    Payload definitions
*/
#pragma pack (1)
// Range sensor
typedef struct
{
    uint32_t  time_ms;			    // System time, ms
    uint32_t  distance;			    // Distance (mm); minimum valid value is 10, and 0 means unavailable
    uint8_t   strength;	            // Signal strength
    uint8_t   precision;	        // Precision
    uint8_t   tof_status;	        // Status
    uint8_t  reserved1;			    // Reserved
    int16_t   flow_vel_x;	        // Optical-flow velocity, X axis
    int16_t   flow_vel_y;	        // Optical-flow velocity, Y axis
    uint8_t   flow_quality;	        // Optical-flow quality
    uint8_t   flow_status;	        // Optical-flow status
    uint16_t  reserved2;	        // Reserved
} MICOLINK_PAYLOAD_RANGE_SENSOR_t;
#pragma pack ()


void micolink_decode(uint8_t data);
extern MICOLINK_PAYLOAD_RANGE_SENSOR_t flow;