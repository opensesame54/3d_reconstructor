#!/usr/bin/python

# Software License Agreement (BSD License)
#
# Copyright (c) 2013, Juergen Sturm, TUM
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions
# are met:
#
#  * Redistributions of source code must retain the above copyright
#    notice, this list of conditions and the following disclaimer.
#  * Redistributions in binary form must reproduce the above
#    copyright notice, this list of conditions and the following
#    disclaimer in the documentation and/or other materials provided
#    with the distribution.
#  * Neither the name of TUM nor the names of its
#    contributors may be used to endorse or promote products derived
#    from this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
# "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
# LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS
# FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE
# COPYRIGHT OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT,
# INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING,
# BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
# LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
# CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
# LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN
# ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
# POSSIBILITY OF SUCH DAMAGE.

"""
This script computes the association between two files based on the timestamps.
"""

import argparse
import sys
import os

def read_file_list(filename):
    """
    Reads a trajectory from a text file. 
    
    File format:
    The file format is "stamp d1 d2 d3 ...", where stamp denotes the timestamp, and
    d1..dn are data associated with this timestamp.
    
    Input:
    filename -- string
    
    Output:
    dict -- dictionary of (stamp,data) tuples
    
    """
    file = open(filename)
    data = file.read()
    lines = data.replace(","," ").replace("\t"," ").split("\n") 
    list = [[v.strip() for v in line.split(" ") if v.strip()!=""] for line in lines if len(line)>0 and line[0]!="#"]
    list = [(float(l[0]),l[1:]) for l in list if len(l)>1]
    return dict(list)

def associate(first_list, second_list,offset,max_difference):
    """
    Associate two dictionaries of (stamp,data). As the time stamps never match exactly,
    we aim to find the closest match for every entry in the first list.
    
    Input:
    first_list -- first dictionary of (stamp,data)
    second_list -- second dictionary of (stamp,data)
    offset -- time offset between both dictionaries (e.g., to model the delay between the sensors)
    max_difference -- search radius for matching entries
    
    Output:
    matches -- list of matched time stamps
    
    """
    first_keys = sorted(first_list.keys())
    second_keys = sorted(second_list.keys())
    potential_matches = [(abs(a - (b + offset)), a, b) 
                       for a in first_keys 
                       for b in second_keys 
                       if abs(a - (b + offset)) < max_difference]
    potential_matches.sort()
    matches = []
    
    # --- THIS IS THE FIX ---
    # We use sets to track used keys instead of deleting them from the dict
    first_used = set()
    second_used = set()
    
    for diff, a, b in potential_matches:
        if a not in first_used and b not in second_used:
            matches.append((a, b))
            first_used.add(a)
            second_used.add(b)
            
    matches.sort()
    return matches

if __name__ == '__main__':
    
    # parse command line
    parser = argparse.ArgumentParser(description='''
    This script computes the association between two files based on the timestamps. 
    ''')
    parser.add_argument('first_file', help='first file (format: timestamp data)')
    parser.add_argument('second_file', help='second file (format: timestamp data)')
    parser.add_argument('--first_only', help='only output associated lines from first file', action='store_true')
    parser.add_argument('--second_only', help='only output associated lines from second file', action='store_true')
    parser.add_argument('--offset', help='time offset added to the timestamps of the second file (default: 0.0)',default=0.0)
    parser.add_argument('--max_difference', help='maximally allowed time difference for matching entries (default: 0.02)',default=0.02)
    args = parser.parse_args()

    first_list = read_file_list(args.first_file)
    second_list = read_file_list(args.second_file)

    matches = associate(first_list, second_list,float(args.offset),float(args.max_difference))    

    if args.first_only:
        for a,b in matches:
            print("%f %s"%(a," ".join(first_list[a])))
    elif args.second_only:
        for a,b in matches:
            print("%f %s"%(b," ".join(second_list[b])))
    else:
        for a,b in matches:
            # This line will no longer cause a KeyError
            print("%f %s %f %s"%(a," ".join(first_list[a]),b," ".join(second_list[b])))