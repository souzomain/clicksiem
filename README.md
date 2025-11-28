# ClickSiem

This project will integrate wazuh and ClickHouse for a better performance in log analytics.

# Why?

Wazuh has limited coorelation events but can parse and generate context alerts. ClickHouse is scalable, fast and easy to create queries.

Why not Opensearch/Elastic? Read my blog post [Wazuh as a product](https://blog.souzo.me/posts/wazuh-as-a-product-part-1/)

# Project

./click_house/ # ClickHouse compose to run the ClickHouse database
./click_server/ # NodeJS server for receive alerts, store in ClickHouse and send webhook 
./click_watcher/ # Python script for FileBeat replacement in wazuh

# End

This is not a production project, this is only for study and proof of concept

See my blog for uderstand what I'm doing.

[Wazuh as a product](https://blog.souzo.me/posts/wazuh-as-a-product-part-1/)
