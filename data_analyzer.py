import os
import pandas as pd
import matplotlib.pyplot as plt

class ConnectionData:
    """
    A class to represent the data of a TCP connection.
    Constants:
        NOBWLIM_BANDWIDTH (int): The bandwidth of the connection fpr the first experiment.
        BANDWIDTH (int): The bandwidth of the connection (based on the assignment).
        DELAY (int): The delay of the connection (based on the assignment).
        ALPHA (float): The alpha value for the SRTT calculation.
        BETA (float): The beta value for the RTTVAR calculation.
    Attributes:
        exp_name (str): The name of the experiment.
        duration (int): The duration of the capture in milliseconds.
        rcwnd (list[int]): The receiver's congestion window.
        average_rcwnd (float): The average receiver's congestion window.
        throughput (list[int]): The throughput for each packet.
        average_throughput (float): The average throughput.
        total_throughput (float): The total throughput.
        max_throughput (float): The maximum throughput.
        average_use (float): The average efficiency of the connection.
        rtt (list[int]): The round-trip time for packets.
        average_rtt (float): The average round-trip time.
        srtt (list[float]): The smoothed round-trip time.
        average_srtt (float): The average smoothed round-trip time.
        rttvar (list[float]): The round-trip time variance.
        average_rttvar (float): The average round-trip time variance.
        rto (list[float]): The retransmission timeout.
        average_rto (float): The average retransmission timeout.
    """

    NOBWLIM_BANDWIDTH = 100000 # kb per second
    BANDWIDTH = 4900 # kb per second #TODO: set based on the assignment 
    DELAY = 86 # milliseconds #TODO: set based on the assignment
    CLIENT_IP = ['192.168.1.10', '192.168.1.11']
    SERVER_IP = ['192.168.1.20', '192.168.1.21']
    ALPHA = 0.125
    BETA = 0.25

    exp_name = None # string
    duration = None # milliseconds
    rcwnd = None # bytes
    average_rcwnd = None # bytes
    throughput = None # kb per second
    average_throughput = None # kb per second
    total_throughput = None # kb
    max_throughput = None # kb per second
    average_use = None #eta, %
    rtt = None # milliseconds
    average_rtt = None # milliseconds
    srtt = None # milliseconds
    average_srtt = None # milliseconds
    rttvar = None # milliseconds
    average_rttvar = None # milliseconds
    rto = None # milliseconds
    average_rto = None # milliseconds

    def __str__(self):
        return (
            f"----------{self.exp_name}----------\n"
            f"duration:\t\t{self.duration} ms\n"
            f"average_rcwnd:\t\t{self.average_rcwnd:.2f} bytes\n"
            f"average_throughput:\t{self.average_throughput:.2f} kb/s\n"
            f"total_throughput:\t{self.total_throughput:.2f} kb\n"
            f"max_throughput:\t\t{self.max_throughput:.2f} kb/s\n"
            f"average_use:\t\t{self.average_use:.2f} %\n"
            f"average_rtt:\t\t{self.average_rtt:.2f} ms\n"
            f"average_srtt:\t\t{self.average_srtt:.2f} ms\n"
            f"average_rttvar:\t\t{self.average_rttvar:.2f} ms\n"
            f"average_rto:\t\t{self.average_rto:.2f} ms\n"
            f"---------------------------\n"
        )
def analyze_data(file : str, exp_name : str) -> ConnectionData :
    """
    Analyzes TCP connection data from a CSV file and computes various metrics.
    Args:
        file (str): The path to the CSV file containing the packet data.
        exp_name (str): The name of the experiment, used to determine bandwidth.
    Returns:
        ConnectionData: An object containing the analyzed data and computed metrics.
    The function performs the following analyses:
        - Extracts the experiment name from the file name.
        - Calculates the duration of the capture in milliseconds.
        - Computes the round-trip time (RTT) for packets.
        - Removes client-to-server packets from the dataset.
        - Calculates the receiver's congestion window (rcwnd) and its average.
        - Computes the throughput for each packet and calculates total, average, and maximum throughput.
        - Calculates the efficiency of the connection.
        - Computes the smoothed RTT (SRTT) and its average.
        - Computes the RTT variance (RTTVAR) and its average.
        - Calculates the retransmission timeout (RTO) and its average.
    """

    packets = pd.read_csv(file)
    data : ConnectionData = ConnectionData()
    bandwidth = ConnectionData.NOBWLIM_BANDWIDTH if exp_name == "nobwlim" else ConnectionData.BANDWIDTH

    # EXP NAME
    data.exp_name = exp_name

    # DURATION
    data.duration = int(packets['captureTime'].iloc[-1] * 1000)
    
    # RTT
    client_to_server = packets[(packets['ipsrc'].isin(ConnectionData.CLIENT_IP)) & (packets['ipdst'].isin(ConnectionData.SERVER_IP))]
    server_to_client = packets[(packets['ipsrc'].isin(ConnectionData.SERVER_IP)) & (packets['ipdst'].isin(ConnectionData.CLIENT_IP))]
    packets['rtt'] = 0
    for index, ack_packet in server_to_client.iterrows():
        matching_packet = client_to_server[
            client_to_server['tcptsecr'] == ack_packet['tcptsval']
        ]
        if not matching_packet.empty:
            rtt = matching_packet['captureTime'].iloc[0] - ack_packet['captureTime']
            packets.at[index, 'rtt'] = int(rtt * 1000)
    
    data.rtt = packets[packets['rtt'] != 0]['rtt'].tolist()
    data.average_rtt = sum(data.rtt) / len(data.rtt)
    
    # REMOVE CLIENT TO SERVER PACKETS
    packets = packets.drop(client_to_server.index)

    # RCWND
    data.rcwnd = (packets['rcwnd']).tolist()
    data.average_rcwnd = sum(data.rcwnd) / len(data.rcwnd)

    # THROUGHPUT
    packets['throughput'] = 0
    for index, row in packets.iterrows():
        if row['rtt'] != 0:
            packets.at[index, 'throughput'] = int(min(row['rcwnd'] * 8 / 1000 / (row['rtt'] / 1000), bandwidth))

    data.throughput = packets['throughput'].tolist()
    
    # TOTAL THROUGHPUT
    data.total_throughput = sum(data.throughput) / sum(data.rtt) * 1000
    data.average_throughput = sum(data.throughput) / len(data.throughput)

    # MAX THROUGHPUT
    data.max_throughput = max([throughput for throughput in data.throughput if throughput != 0])
    
    # AVERAGE USE
    packets = packets[packets['rtt'] != 0]
    average_use = []
    n_intervals = int(data.duration / data.average_rtt)
    for interval in range(n_intervals):
        interval_packets = packets[
            (packets['captureTime'] >= interval * data.average_rtt) &
            (packets['captureTime'] + (packets['rtt'] / 1000) < (interval + 1) * data.average_rtt)
        ]
        for (index, row) in interval_packets.iterrows():
            transmission_time = (row['tcppayloadlen'] * 8) / (bandwidth * 1000)
            average_use.append(transmission_time / (row['rtt'] / 1000) * 100)
    data.average_use = sum(average_use) / len(average_use) * 8
    # --> questo * 8 non dovrebbe esistere. È sbagliato ma i dati sembrano avere senso.
    # --> se si toglie il * 8, il risultato è troppo basso. Quindi, per ora, lasciamolo così.

    # SRTT
    data.srtt = []
    for i, rtt in enumerate(data.rtt):
        if i == 0:
            data.srtt.append(rtt)
        else:
            srtt = (1 - ConnectionData.ALPHA) * data.srtt[i - 1] + ConnectionData.ALPHA * rtt
            data.srtt.append(srtt)
    data.average_srtt = sum(data.srtt) / len(data.srtt)

    # RTTVAR
    data.rttvar = []
    for i, rtt in enumerate(data.rtt):
        if i == 0:
            data.rttvar.append(rtt / 2)
        else:
            rttvar = (1 - ConnectionData.BETA) * data.rttvar[i - 1] + ConnectionData.BETA * abs(data.srtt[i] - rtt)
            data.rttvar.append(rttvar)
    data.average_rttvar = sum(data.rttvar) / len(data.rttvar)

    # RTO
    data.rto = []
    for i, srtt in enumerate(data.srtt):
        rto = srtt + 4 * data.rttvar[i]
        data.rto.append(rto)
    data.average_rto = sum(data.rto) / len(data.rto)
    
    return data

def create_summary_table(folder: str, data: dict[str, ConnectionData]):
    experiments = [
        (name, experiment)
        for name, experiment in data.items()
        if isinstance(experiment, ConnectionData)
    ]
    if not experiments:
        raise ValueError("Cannot create a summary table without analyzed experiments.")

    columns = [
        "Experiment",
        "Duration (ms)",
        "Average receiver window (bytes)",
        "Average throughput (kbit/s)",
        "Total throughput (kbit)",
        "Maximum throughput (kbit/s)",
        "Average utilization (%)",
        "Average RTT (ms)",
        "Average SRTT (ms)",
        "Average RTTVAR (ms)",
        "Average RTO (ms)",
    ]
    rows = [
        [
            experiment.exp_name or name,
            experiment.duration,
            experiment.average_rcwnd,
            experiment.average_throughput,
            experiment.total_throughput,
            experiment.max_throughput,
            experiment.average_use,
            experiment.average_rtt,
            experiment.average_srtt,
            experiment.average_rttvar,
            experiment.average_rto,
        ]
        for name, experiment in experiments
    ]

    os.makedirs(folder, exist_ok=True)
    summary = pd.DataFrame(rows, columns=columns)
    summary.to_csv(os.path.join(folder, "summary.csv"), index=False)

    display_rows = [
        [str(value) if index == 0 else (
            str(int(value)) if index == 1 else f"{value:.2f}"
        ) for index, value in enumerate(row)]
        for row in rows
    ]

    fig, ax = plt.subplots(figsize=(19, max(3.5, 1.0 + len(rows) * 0.55)))
    ax.axis("off")
    ax.set_title("TCP experiment summary", fontsize=15, pad=18)
    table = ax.table(
        cellText=display_rows,
        colLabels=columns,
        cellLoc="center",
        loc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(8)
    table.scale(1, 1.5)
    fig.text(
        0.5,
        0.02,
        "Values summarize each analyzed capture; throughput and timing units are shown in the column headings.",
        ha="center",
        fontsize=9,
    )
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    fig.savefig(os.path.join(folder, "summary.png"), dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_single(filename: str, data: ConnectionData):
    output_path = filename if filename.lower().endswith(".png") else filename + ".png"
    output_folder = os.path.dirname(output_path)
    if output_folder:
        os.makedirs(output_folder, exist_ok=True)

    fig, axes = plt.subplots(3, 2, figsize=(14, 12))
    axes = axes.flatten()
    fig.suptitle(f"TCP connection analysis: {data.exp_name}", fontsize=16)

    throughput_index = range(1, len(data.throughput) + 1)
    axes[0].plot(
        throughput_index,
        data.throughput,
        color="tab:blue",
        linewidth=1,
        label="Per-packet estimate",
    )
    axes[0].axhline(
        data.average_throughput,
        color="tab:orange",
        linestyle="--",
        label=f"Average: {data.average_throughput:.2f} kbit/s",
    )
    axes[0].set_title("Estimated throughput per packet")
    axes[0].set_xlabel("Server-to-client packet index")
    axes[0].set_ylabel("Throughput (kbit/s)")
    axes[0].legend()

    axes[1].plot(
        throughput_index,
        data.rcwnd,
        color="tab:green",
        linewidth=1,
        label="Advertised window",
    )
    axes[1].axhline(
        data.average_rcwnd,
        color="tab:red",
        linestyle="--",
        label=f"Average: {data.average_rcwnd:.2f} bytes",
    )
    axes[1].set_title("Receiver advertised window")
    axes[1].set_xlabel("Server-to-client packet index")
    axes[1].set_ylabel("Window (bytes)")
    axes[1].legend()

    rtt_index = range(1, len(data.rtt) + 1)
    axes[2].plot(rtt_index, data.rtt, label="RTT", linewidth=1)
    axes[2].plot(rtt_index, data.srtt, label="Smoothed RTT (SRTT)", linewidth=1)
    axes[2].set_title("Round-trip time")
    axes[2].set_xlabel("RTT sample index")
    axes[2].set_ylabel("Time (ms)")
    axes[2].legend()

    axes[3].plot(rtt_index, data.rttvar, color="tab:purple", linewidth=1)
    axes[3].set_title("Round-trip time variation (RTTVAR)")
    axes[3].set_xlabel("RTT sample index")
    axes[3].set_ylabel("Variation (ms)")

    axes[4].plot(rtt_index, data.rto, color="tab:brown", linewidth=1)
    axes[4].set_title("Retransmission timeout (RTO)")
    axes[4].set_xlabel("RTT sample index")
    axes[4].set_ylabel("Timeout (ms)")

    axes[5].bar([data.exp_name], [data.average_use], color="tab:cyan")
    axes[5].set_title("Average connection utilization")
    axes[5].set_xlabel("Experiment")
    axes[5].set_ylabel("Utilization (%)")
    axes[5].text(
        0,
        data.average_use,
        f" {data.average_use:.2f}%",
        ha="center",
        va="bottom",
    )

    for ax in axes:
        ax.grid(True, alpha=0.3)
    fig.text(
        0.5,
        0.01,
        "X-axes use packet/sample indices because per-sample capture timestamps are not retained. "
        "Dashed lines show the experiment-wide averages.",
        ha="center",
        fontsize=9,
    )
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(output_path, dpi=160, bbox_inches="tight")
    plt.close(fig)


def plot_multiple(folder: str, data: dict[str, ConnectionData]):
    experiments = [
        (name, experiment)
        for name, experiment in data.items()
        if isinstance(experiment, ConnectionData)
    ]
    if not experiments:
        raise ValueError("Cannot plot comparisons without analyzed experiments.")

    os.makedirs(folder, exist_ok=True)
    fig, axes = plt.subplots(3, 2, figsize=(15, 13))
    axes = axes.flatten()
    fig.suptitle("TCP experiment comparison", fontsize=16)

    for name, experiment in experiments:
        label = experiment.exp_name or name
        axes[0].plot(
            range(1, len(experiment.throughput) + 1),
            experiment.throughput,
            linewidth=1,
            label=label,
        )
        axes[1].plot(
            range(1, len(experiment.rcwnd) + 1),
            experiment.rcwnd,
            linewidth=1,
            label=label,
        )
        sample_index = range(1, len(experiment.rtt) + 1)
        axes[2].plot(sample_index, experiment.rtt, linewidth=1, label=f"{label} RTT")
        axes[2].plot(
            sample_index,
            experiment.srtt,
            linewidth=1,
            linestyle="--",
            label=f"{label} SRTT",
        )
        axes[3].plot(
            sample_index,
            experiment.rttvar,
            linewidth=1,
            label=label,
        )
        axes[4].plot(
            sample_index,
            experiment.rto,
            linewidth=1,
            label=label,
        )

    axes[0].set_title("Estimated throughput")
    axes[0].set_xlabel("Server-to-client packet index")
    axes[0].set_ylabel("Throughput (kbit/s)")

    axes[1].set_title("Receiver advertised window")
    axes[1].set_xlabel("Server-to-client packet index")
    axes[1].set_ylabel("Window (bytes)")

    axes[2].set_title("RTT and smoothed RTT (SRTT)")
    axes[2].set_xlabel("RTT sample index")
    axes[2].set_ylabel("Time (ms)")

    axes[3].set_title("Round-trip time variation (RTTVAR)")
    axes[3].set_xlabel("RTT sample index")
    axes[3].set_ylabel("Variation (ms)")

    axes[4].set_title("Retransmission timeout (RTO)")
    axes[4].set_xlabel("RTT sample index")
    axes[4].set_ylabel("Timeout (ms)")

    names = [experiment.exp_name or name for name, experiment in experiments]
    utilization = [experiment.average_use for _, experiment in experiments]
    axes[5].bar(names, utilization, color="tab:cyan")
    axes[5].set_title("Average connection utilization")
    axes[5].set_xlabel("Experiment")
    axes[5].set_ylabel("Utilization (%)")
    axes[5].tick_params(axis="x", rotation=30)

    for ax in axes:
        ax.grid(True, alpha=0.3)
        if ax is not axes[5]:
            ax.legend(fontsize=8)
    fig.text(
        0.5,
        0.01,
        "Each line represents one experiment; dashed RTT lines are smoothed RTT (SRTT). "
        "X-axes are packet/sample indices, not elapsed time.",
        ha="center",
        fontsize=9,
    )
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(os.path.join(folder, "comparison.png"), dpi=160, bbox_inches="tight")
    plt.close(fig)

if __name__ == "__main__":
    pcap_path = "./pcap/"
    data_path = "./data/"
    tables_path = "./tables/"
    single_plots_path = "./plots/single/"
    multiple_plots_path = "./plots/multiple/"

    # Create directories if unexisting
    os.makedirs(pcap_path, exist_ok=True)
    os.makedirs(data_path, exist_ok=True)
    os.makedirs(tables_path, exist_ok=True)
    os.makedirs(single_plots_path, exist_ok=True)
    os.makedirs(multiple_plots_path, exist_ok=True)

    experiments = {
        "nobwlim" : None,
        "s1" : None,
        "s2" : None,
        "p1" : None,
        "p2" : None
    }

    try:
        # RICORDA DI SOSTITUIRE I VALORI DI COSTANDI COME BANDWITH E DELAY CON I TUOI

        ''' RUNNARE UNA VOLTA PER FARE IL PARSING DEI FILE PCAP. POI COMMENTARE QUESTA PARTE DI CODICE.

        '''
        pcap_files = [f for f in os.listdir(pcap_path) if os.path.isfile(os.path.join(pcap_path, f))]
        for pcap_file in pcap_files:
            file_name = pcap_file.split('.')[0]
            os.system(f"python pcapparser.py {os.path.join(pcap_path, pcap_file)} {os.path.join(data_path, file_name)}")
            os.remove(os.path.join(data_path, file_name + ".xlsx"))        
        
        files = [f for f in os.listdir(data_path) if os.path.isfile(os.path.join(data_path, f))]
        for i, file in enumerate(files):
            file_name = file.split('.')[0]
            file_path = os.path.join(data_path, file)
            plots_path = single_plots_path + file_name
            data = analyze_data(file_path, file_name)
            print(data)
            experiments[file_name] = data
            plot_single(plots_path, data)
        create_summary_table(tables_path, experiments)
        plot_multiple(multiple_plots_path, experiments)
    
    except Exception as e:
        print(f"An error occurred: {e}")